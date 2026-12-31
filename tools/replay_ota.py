"""Replay the synthetic OTA locally. Only --simulate runs the reviewed example deck."""

import argparse
import json
import math
import re
import subprocess
from decimal import Decimal
from pathlib import Path

OTA = Path(__file__).resolve().parents[1] / 'examples/two-stage-ota'
METRICS = {'gain_db': 'gain', 'crossover_hz': 'crossover',
           'phase_margin_deg': 'phase_margin', 'power_uw': 'power_uw'}
ROUNDS = ('baseline', 'round_1', 'round_2')


def load(name):
    return (OTA / name).read_text(encoding='utf-8')


def bind(controls, proposal):
    """Bind all targets from the original baseline. Never round an illegal proposal."""
    if proposal.keys() != controls.keys():
        raise ValueError('missing or unexpected control')
    result = {}
    for key, spec in controls.items():
        value = proposal[key]
        if type(value) not in (int, float) or not spec['min'] <= value <= spec['max']:
            raise ValueError('scale outside allowed range')
        scale = Decimal(str(value))
        if (scale - 1) % Decimal(str(spec['step'])):
            raise ValueError('off-grid scale')
        for target in spec['targets']:
            if target in result:
                raise ValueError('overlapping control bindings')
            result[target] = Decimal(str(spec['baseline'])) * scale
    return result


def margins(point):
    if not isinstance(point, dict) or point.keys() != METRICS.keys():
        raise ValueError('missing or unknown measurement; cannot score')
    if any(type(x) not in (int, float) or not math.isfinite(x) for x in point.values()):
        raise ValueError('invalid measurement')
    if point['crossover_hz'] <= 0 or point['power_uw'] <= 0:
        raise ValueError('invalid frequency or supply power')
    return {'gain_db': point['gain_db'] - 70,
            'crossover_pct': (point['crossover_hz'] - 20e6) / 20e6 * 100,
            'phase_deg': point['phase_margin_deg'] - 55,
            'power_pct': (260 - point['power_uw']) / 260 * 100}


def worst_case(results, required):
    """Do not drop a failed or untested condition when taking a minimum."""
    if not required or any(results.get(name) is None for name in required):
        return None
    values = [margins(results[name]) for name in required]
    return {key: min(row[key] for row in values) for key in values[0]}


def parse_measurements(output):
    # ngspice can exit zero after an error. Require every named result exactly once.
    if re.search(r'(?im)^\s*(?:error|warning)\b|\b(?:failed|aborted)\b', output):
        raise ValueError('simulator diagnostics need review')
    point = {}
    for metric, label in METRICS.items():
        hits = re.findall(rf'(?m)^{label}[ \t]*=[ \t]*(\S+)', output)
        if len(hits) != 1:
            raise ValueError('missing or repeated measurement')
        point[metric] = float(hits[0])
    margins(point)
    return point


def simulate(bound, renamed):
    bench = load('source/testbench.sp')
    instance = 'Xdut stim y y vp 0 EmberOTA width=8u bias=40u comp=1.2p'
    if bench.count(instance) != 1 or bound['M31.W'] != bound['M32.W']:
        raise ValueError('check testbench and matched width binding')
    if renamed:
        bench = bench.replace('.include circuit.sp', '.include ../levels/L1.sp')
        cell, width, bias, comp = 'S2', 'k1', 'k2', 'k3'
    else:
        cell, width, bias, comp = 'EmberOTA', 'width', 'bias', 'comp'
    line = (f"Xdut stim y y vp 0 {cell} {width}={bound['M31.W']}u "
            f"{bias}={bound['Itail.DC']}u {comp}={bound['Cstab.C']}p")
    proc = subprocess.run(['ngspice', '-n', '-b'], cwd=OTA / 'source', input=bench.replace(instance, line),
                          text=True, capture_output=True, timeout=30, check=True)
    return parse_measurements(proc.stdout + '\n' + proc.stderr)


def replay(run_simulator=False):
    controls = json.loads(load('review/controls.json'))
    proposals = json.loads(load('review/proposals.json'))
    records = json.loads(load('source/characterization.json'))
    if records.get('condition') != 'nominal' or set(proposals) != set(ROUNDS):
        raise ValueError('unexpected condition or round set')
    for name in ROUNDS:
        bound = bind(controls, proposals[name])
        point = records[name]
        if run_simulator:
            original = simulate(bound, False)
            renamed = simulate(bound, True)
            for key in METRICS:
                if not math.isclose(original[key], renamed[key], rel_tol=1e-5):
                    raise ValueError(f'{name}: L1 mismatch in {key}')
                if not math.isclose(original[key], point[key], rel_tol=1e-3):
                    raise ValueError(f'{name}: stored result differs in {key}')
            point = original
        slack = worst_case({'nominal': point}, ['nominal'])
        if slack is None:
            raise ValueError('nominal measurement missing')
        # Fixed W*L in um^2: 2*16 + 32 + 64 + 16, all with L = 1 um.
        area = 144 + float(bound['M31.W'] + bound['M32.W'])
        yield {'round': name, 'nominal_pass': min(slack.values()) >= 0,
               'bindings': {k: float(v) for k, v in bound.items()}, 'margins': slack,
               'power_uw': point['power_uw'], 'gate_area_um2': area}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--simulate', action='store_true', help='run the bundled decks with ngspice')
    args = parser.parse_args()
    try:
        rows = list(replay(args.simulate))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
    print(json.dumps({'mode': 'simulated' if args.simulate else 'recorded', 'owner_only': rows}, indent=2))


if __name__ == '__main__':
    main()
