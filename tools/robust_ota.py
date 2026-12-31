"""Opt-in synthetic OTA lab. Results are private engineering evidence, not a brief."""

import argparse
import json
import math
import random
import re
import subprocess
from dataclasses import dataclass
from decimal import Decimal

from tools import replay_ota as ota


@dataclass(frozen=True)
class Condition:
    name: str
    load_pf: float = 2.0
    supply: float = 1.8
    temp_c: float = 27
    kp_scale: float = 1.0


LOADS = [Condition('nominal'), Condition('light', 1.8), Condition('heavy', 2.2)]
CORNERS = LOADS + [Condition('slow_hot', 2.2, 1.71, 85, 0.90),
                   Condition('fast_cold', 1.8, 1.89, -20, 1.10)]
DIAGNOSTICS = {'gm_id': 'gm/id', 'intrinsic_gain': 'gm/gds',
               'vdsat_v': 'vdsat', 'headroom_v': 'vds-vdsat'}


def variation(seed, count):
    rng = random.Random(seed)
    return [Condition(f'draw_{i}', rng.gauss(2, .05), rng.gauss(1.8, .015),
                      27, rng.gauss(1, .025)) for i in range(count)]


def deck(bound, condition):
    """Inline only the repository's teaching cell. Never accept caller-supplied netlists."""
    source = ota.load('source/circuit.sp')
    bench = ota.load('source/testbench.sp')
    if bound['M31.W'] != bound['M32.W']:
        raise ValueError('matched pair broken')
    for kp in (100, 50):
        if source.count(f'kp={kp}u') != 1:
            raise ValueError('unexpected process model')
        source = source.replace(f'kp={kp}u', f'kp={kp * condition.kp_scale:.10g}u')
    device = '@m.xdut.xfront.m31'
    diagnostics = []
    for label, expression in DIAGNOSTICS.items():
        formula = re.sub('[a-z]+', lambda m: f'{device}[{m[0]}]', expression)
        diagnostics.append(f'let {label} = {formula}\nprint {label}')
    replacements = {
        '.temp 27': f'.temp {condition.temp_c}',
        'Vrail vp 0 1.8': f'Vrail vp 0 {condition.supply:.10g}',
        'Cload y 0 2p': f'Cload y 0 {condition.load_pf:.10g}p',
        'width=8u bias=40u comp=1.2p': (
            f"width={bound['M31.W']}u bias={bound['Itail.DC']}u comp={bound['Cstab.C']}p"),
        'op\nlet': 'op\n' + '\n'.join(diagnostics) + '\nlet',
        '.include circuit.sp': source,  # Inline last, after editing the instance parameters.
    }
    for old, new in replacements.items():
        if bench.count(old) != 1:
            raise ValueError('unexpected teaching fixture')
        bench = bench.replace(old, new)
    return bench


def simulate(bound, condition):
    proc = subprocess.run(['ngspice', '-n', '-b'], input=deck(bound, condition),
                          cwd=ota.OTA / 'source', text=True, capture_output=True, timeout=30, check=True)
    point = ota.parse_measurements(proc.stdout + '\n' + proc.stderr)
    op = {}
    for label in DIAGNOSTICS:
        hits = re.findall(rf'(?m)^{label}[ \t]*=[ \t]*(\S+)', proc.stdout)
        if len(hits) != 1 or not math.isfinite(float(hits[0])):
            raise ValueError('missing operating-point diagnostic')
        op[label] = float(hits[0])
    return point, op


def evaluate(bound, cases, draws, runner=simulate):
    if not cases or len({c.name for c in cases + draws}) != len(cases + draws):
        raise ValueError('expected distinct named conditions')
    results, failed = {}, []
    nominal_op = None
    for case in cases + draws:
        try:
            point, diagnostics = runner(bound, case)
            slack = ota.margins(point)
            if case.name == 'nominal':
                nominal_op = diagnostics
            results[case.name] = {'margins': slack, 'power_uw': point['power_uw']}
        except (ValueError, subprocess.SubprocessError):
            failed.append(case.name)
    corner_rows = {c.name: results.get(c.name) for c in cases}
    worst = None
    if all(corner_rows.values()):
        worst = {metric: min(row['margins'][metric] for row in corner_rows.values())
                 for metric in ota.MARGINS.values()}
    passed = sum(d.name in results and min(results[d.name]['margins'].values()) >= 0 for d in draws)
    return {'corners': corner_rows, 'failed': failed, 'nominal_op': nominal_op,
            'worst_margins': worst, 'corner_pass': worst is not None and min(worst.values()) >= 0,
            'worst_power_uw': None if worst is None else max(r['power_uw'] for r in corner_rows.values()),
            'area_proxy_um2': 144 + float(bound['M31.W'] + bound['M32.W']),
            'variation': {'requested': len(draws), 'passed': passed,
                          'failed_runs': sum(d.name in failed for d in draws)}}


def pareto(rows):
    costs = {name: (r['worst_power_uw'], r['area_proxy_um2']) for name, r in rows.items()
             if r['corner_pass'] and not r['failed']}
    return [name for name, pair in costs.items()
            if not any(a <= pair[0] and b <= pair[1] and (a, b) != pair for a, b in costs.values())]


def sensitivity(controls, proposal, runner=simulate):
    slopes = {}
    for key, control in controls.items():
        samples = []
        for sign in (-1, 1):
            scale = Decimal(str(proposal[key])) + sign * Decimal(str(control['step']))
            bound = ota.bind(controls, dict(proposal, **{key: float(scale)}))
            samples.append(runner(bound, LOADS[0])[0])
        slopes[key] = {k: (samples[1][k] - samples[0][k]) / 2 for k in ota.METRICS}
    return slopes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--simulate', action='store_true', required=True, help='run bundled fixtures locally')
    parser.add_argument('--envelope', choices=('loads', 'corners'), default='corners')
    parser.add_argument('--seed', type=int, default=17)
    parser.add_argument('--samples', type=int, default=8)
    args = parser.parse_args()
    if not 0 <= args.samples <= 200:
        parser.error('choose 0 to 200 exploratory draws per point')
    draws = variation(args.seed, args.samples)
    cases = LOADS if args.envelope == 'loads' else CORNERS
    try:
        controls = ota.record('review/controls.json')
        proposals = ota.record('review/proposals.json')
        probes = ota.record('review/load-probes.json')
        if set(proposals) != set(ota.ROUNDS) or proposals.keys() & probes.keys():
            raise ValueError('ambiguous proposal inventory')
        proposals.update(probes)
        rows = {key: evaluate(ota.bind(controls, proposal), cases, draws)
                for key, proposal in proposals.items()}
        slopes = sensitivity(controls, proposals['round_2'])
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
    print(json.dumps({'seed': args.seed, 'envelope': args.envelope, 'owner_only': rows,
                      'corner_front': pareto(rows),
                      'round_2_nominal_delta_per_step': slopes}, indent=2, allow_nan=False))
    return int(any(r['failed'] for r in rows.values()))


if __name__ == '__main__':
    raise SystemExit(main())
