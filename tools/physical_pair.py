"""Opt-in Magic/Netgen regression for one invented SG13G2 cell, not a sign-off flow."""

import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

CELL = Path(__file__).resolve().parents[1] / 'examples/layout/physical'
# Change detectors for the tested public decks. Review all local tools and Tcl before running.
DECKS = {
    'magic/ihp-sg13g2.tech': '0a0e1666da3fa38d7faefe340576102ddc558727a3f6f7f666e92f50a1dc568d',
    'magic/ihp-sg13g2-drc.tech': 'd22e996199253a8061e9fddeca0c61317a485cc0c8e7b7ea7ed690093bcfb316',
    'magic/ihp-sg13g2-extract.tech': '67fabbbece2beb65baf3fc8e6eb8b55668f14d23b83decc60f49d06df8e1896c',
    'magic/ihp-sg13g2-cifin.tech': '63674b844c075122ad4a21c43c71f8620bf2265423c754ddd6e1967364e21df3',
    'magic/ihp-sg13g2-cifout.tech': 'f0764be1a6ee0b3f5b3a614c7066b6e2e71c1b66e5a67a10c6a7165d60a8cc9b',
    'netgen/ihp-sg13g2_setup.tcl': '9981101e0bbe9d8f6af656f03475d0d00fb7507559645e85e4d9d5f704b3878e',
}
# Mutate the exercise only; never change the reference, checks or kit.
FAULTS = {'width': 'rect m1 -3000 3550 -1000 3610',
          'short': 'rect m1 -2000 -1000 2000 -600',
          'unequal': 'rect m1 -2700 1400 -1300 2000'}


def geometry(log):
    shapes = Counter()
    for line in log.splitlines():
        if line.startswith('RECT '):
            _, layer, x1, y1, x2, y2 = line.split()
            shapes[layer, int(x1), int(y1), int(x2), int(y2)] += 1
    mirrored = Counter({(layer, -x2, y1, -x1, y2): n
                        for (layer, x1, y1, x2, y2), n in shapes.items()})
    ring = [(-8200, -3000, 8200, -2400), (-8200, 4400, 8200, 5000),
            (-8200, -2400, -7600, 4400), (7600, -2400, 8200, 4400)]
    intact = all(shapes[(layer,) + rect] == 1 for layer in ('psd', 'm1') for rect in ring)
    counts = Counter(layer for layer, *_ in shapes.elements())
    shared = all(shapes['ndiff', x-1500, 0, x+1500, 1000] and shapes['ndc', x-200, 300, x+200, 700]
                 for x in (-2000, 2000))
    return {'mirrored_routes': bool(shapes) and shapes == mirrored,
            'guard': intact and counts['psc'] == 4,
            'shared_diffusion': shared and counts['ndiff'] == 4 and counts['ndc'] == 10,
            'six_gates': counts['pc'] == 6}


def caps(text):
    """Incident coupling sums, not equivalent capacitance under a switching waveform."""
    sums = dict.fromkeys(('DA', 'DB', 'GA', 'GB'), 0.0)
    seen = set()
    for line in text.splitlines():
        if not line.startswith('C'):
            continue
        name, a, b, raw = line.split()
        value = float(raw[:-1]) if raw.endswith('f') else None
        if not value or not math.isfinite(value) or value < 0 or a == b or name in seen:
            raise ValueError('unexpected extracted capacitor')
        seen.add(name)
        for pin in (a, b):
            if pin in sums:
                sums[pin] += value
            elif pin not in ('S', 'BULK'):
                raise ValueError('unexpected extracted node')
    if not all(sums.values()):
        raise ValueError('missing extracted capacitances')
    return sums


def lvs_passed(comparison, extracted):
    devices = [line for line in extracted.splitlines() if line.startswith('X')]
    return (re.findall(r'(?m)^Final result: (.*)$', comparison) == ['Circuits match uniquely.']
            and 'Device classes pair and pair are equivalent.' in comparison
            and not re.search(r'(?i)mismatch|property errors|do not match', comparison)
            and len(devices) == 6 and all(' sg13_lv_nmos l=0.3u w=1u ' in line for line in devices))


def run(kit, fault):
    for name, digest in DECKS.items():
        if hashlib.sha256((kit / name).read_bytes()).hexdigest() != digest:
            raise ValueError('deck differs from tested revision')
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        drawing = (CELL / 'pair.tcl').read_text()
        if fault:
            drawing = drawing.replace('select top cell', FAULTS[fault] + '\nselect top cell')
        (work / 'pair.tcl').write_text(drawing)
        shutil.copyfile(CELL / 'reference.spice', work / 'reference.spice')

        def execute(command):
            return subprocess.run(command, cwd=work, text=True, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  check=True, timeout=60).stdout

        log = execute(['magic', '-dnull', '-noconsole', '-rcfile',
                       kit / 'magic/ihp-sg13g2.magicrc', 'pair.tcl'])
        if 'COMPLETE ihp-sg13g2' not in log or 'STYLE drc(full)' not in log:
            raise ValueError('missing verification evidence')
        report = geometry(log)
        report['drc'] = re.findall(r'(?m)^VIOLATIONS[ \t]*(.*)$', log) == ['']
        report['extraction_clean'] = re.findall(r'(?m)^FEEDBACK (.*)$', log) == ['0']
        execute(['netgen', '-batch', 'lvs', 'pair.spice pair', 'reference.spice pair',
                 kit / 'netgen/ihp-sg13g2_setup.tcl', 'comparison.log'])
        report['lvs'] = lvs_passed((work / 'comparison.log').read_text(), (work / 'pair.spice').read_text())
        sums = None
        if report['lvs'] and report['drc'] and report['extraction_clean']:
            sums = caps((work / 'parasitic.spice').read_text())
            report['balanced'] = all(abs(sums[k+'A'] - sums[k+'B']) <= 0.001 for k in ('G', 'D'))
        return {'checks': report, 'incident_ff': sums, 'passed': all(report.values()) and sums is not None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-ihp', type=Path, required=True, help='trusted ihp-sg13g2/libs.tech directory')
    parser.add_argument('--fault', choices=FAULTS, help='inject a negative control')
    args = parser.parse_args()
    try:
        report = run(args.run_ihp.resolve(), args.fault)
    except (OSError, ValueError, subprocess.SubprocessError):
        parser.error('verification incomplete; check local tools, public deck versions and fixture')
    print(json.dumps(report, indent=2))
    return int(not report['passed'])


if __name__ == '__main__':
    raise SystemExit(main())
