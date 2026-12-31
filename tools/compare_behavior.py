"""Compare synthetic port models to the transistor fixture with an external follower load."""

import argparse
import json
import math
import subprocess
import tempfile
from pathlib import Path

from tools import replay_ota as ota

MODELS = ota.OTA.parent / 'behavioral/review'
LIMITS = {'dc_uv': 50, 'loop_db': 1, 'phase_deg': 4, 'step_mv': .25}
# name, external load (pF), bias (V), step (mV)
CASES = [('fit', 2, .9, 5), ('held_light', 1.6, .895, -5), ('held_heavy', 2.4, .905, 5)]


def bench(kind, load, bias, step):
    if kind == 'reference':
        model, instance = ota.load('source/circuit.sp'), 'Xdut stim y y vp 0 EmberOTA'
    elif kind == 'spice':
        model, instance = (MODELS / 'port.sp').read_text(), 'Xdut stim y y vp 0 portfit'
    elif kind == 'va':
        model, instance = '.model mac portfit', 'Ndut stim y y vp 0 mac'
    else:
        raise ValueError('unknown model')
    return f'''Synthetic follower comparison
{model}
.temp 27
.options reltol=1e-6 vntol=1e-9
Vrail vp 0 1.8
Vin stim 0 dc {bias} ac 1 pwl(0 {bias} 10n {bias} 11n {bias+step*1e-3})
{instance}
Cload y 0 {load}p
.control
{'pre_osdi ./port.osdi' if kind == 'va' else ''}
set wr_singlescale
set numdgt=12
dc Vin {bias-.02:.3f} {bias+.02:.3f} 0.01
wrdata dc.txt v(y)
ac dec 10 1 100Meg
let loop = v(y)/(v(stim)-v(y))
let gain = db(loop)
let phase = 180/pi*cph(loop)
wrdata ac.txt gain phase
tran 0.5n 100n 0 0.1n
linearize v(y)
wrdata step.txt v(y)
quit
.endc
.end
'''


def validate(traces, bias):
    if traces.keys() != {'dc', 'ac', 'step'}:
        raise ValueError('missing response')
    for name, width, axis in [
            ('dc', 2, [bias-.02 + n*.01 for n in range(5)]),
            ('ac', 3, [10**(n/10) for n in range(81)]),
            ('step', 2, [n*.5e-9 for n in range(201)])]:
        rows = traces[name]
        if len(rows) != len(axis) or any(len(row) != width or not all(map(math.isfinite, row))
                                        or not math.isclose(row[0], x, rel_tol=1e-8, abs_tol=1e-17)
                                        for row, x in zip(rows, axis)):
            raise ValueError(f'incomplete or incompatible {name} trace')


def simulate(kind, load, bias, step, compiled):
    # Fresh working directory prevents a failed simulation from reusing earlier traces.
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        if kind == 'va':
            (work / 'port.osdi').write_bytes(compiled.read_bytes())
        proc = subprocess.run(['ngspice', '-b', '-n'], cwd=work, input=bench(kind, load, bias, step),
                              text=True, capture_output=True, check=True, timeout=45)
        if any(term in (proc.stdout + proc.stderr).lower() for term in ('error', 'warning', 'failed', 'aborted')):
            raise ValueError('simulator diagnostics need review')
        return {name: [list(map(float, line.split())) for line in (work / f'{name}.txt').read_text().splitlines()]
                for name in ('dc', 'ac', 'step')}


def compare(original, candidate, bias):
    validate(original, bias)
    validate(candidate, bias)

    def peak(name, col):
        return max(abs(a[col] - b[col]) for a, b in zip(original[name], candidate[name]))

    errors = {'dc_uv': peak('dc', 1)*1e6, 'loop_db': peak('ac', 1),
              'phase_deg': peak('ac', 2), 'step_mv': peak('step', 1)*1e3}
    return {'peak_absolute_errors': errors, 'passed': all(errors[k] <= v for k, v in LIMITS.items())}


def evaluate(backends):
    reports = {}
    with tempfile.TemporaryDirectory() as tmp:
        compiled = Path(tmp) / 'port.osdi'
        if 'va' in backends:
            subprocess.run(['openvaf-r', MODELS / 'port.va', '-o', compiled], cwd=tmp,
                           capture_output=True, check=True, timeout=60)
        for name, load, bias, step in CASES:
            reference = simulate('reference', load, bias, step, None)
            reports[name] = {b: compare(reference, simulate(b, load, bias, step, compiled), bias)
                             for b in backends}
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--simulate', required=True, choices=['spice', 'va', 'both'])
    args = parser.parse_args()
    try:
        reports = evaluate(['spice', 'va'] if args.simulate == 'both' else [args.simulate])
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.error(f'comparison incomplete: {exc}')
    print(json.dumps({'limits': LIMITS, 'owner_only': reports}, indent=2, allow_nan=False))
    return int(not all(row['passed'] for case in reports.values() for row in case.values()))


if __name__ == '__main__':
    raise SystemExit(main())
