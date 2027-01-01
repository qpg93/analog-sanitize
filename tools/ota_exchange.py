"""Owner-side synthetic sizing exercise. Draft locally; never send or approve anything."""

import argparse
import csv
import hashlib
import importlib
import json
import re
import secrets
import subprocess
from decimal import Decimal, DecimalException
from pathlib import Path

from tools import export_ota
from tools import replay_ota as ota

policy = importlib.import_module('skills.analog-sanitize.scripts.validate_policy')
require = policy.require
STAGES = ('round-1', 'round-2', 'final')
INPUTS = ('source/circuit.sp', 'source/testbench.sp', 'source/limits.json', 'source/characterization.json',
          'review/controls.json', 'review/proposals.json', 'review/exchange-policy.json', 'levels/L3.md')
ROLES = {'input_width': ('matched input widths together', ['M31.W', 'M32.W'], 'um'),
         'tail_current': ('one shared tail current', ['Itail.DC'], 'uA'),
         'compensation': ('effective compensation capacitor', ['Cstab.C'], 'pF')}
LABELS = {'gain_db': 'Low-frequency gain', 'crossover_hz': 'First falling unity crossover',
          'phase_margin_deg': 'Phase margin at that crossing', 'power_uw': 'Total DC supply power'}
TEXT_FIELDS = {'expected_effect', 'risk', 'local_check'}


def write_json(path, data):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write('\n')


def controls():
    table = ota.record('review/controls.json')
    ota.validate_controls(table)
    require(table.keys() == ROLES.keys())
    for key, (_, targets, unit) in ROLES.items():
        spec = table[key]
        require(spec['targets'] == targets and spec['unit'] == unit)
        for field in ('min', 'max', 'step'):
            require(float(f"{spec[field]:.2f}") == spec[field] and spec[field] < 2)
    return table


def validate_proposal(answer, number, request_id, table):
    require(isinstance(answer, dict) and re.fullmatch('[a-f0-9]{32}', request_id))
    require(answer.keys() == {'format', 'request_id', 'round', 'scales'} | TEXT_FIELDS)
    require(answer['format'] == 'ota-proposal-1' and answer['request_id'] == request_id)
    require(type(answer['round']) is int and answer['round'] == number and number in (1, 2))
    for key in TEXT_FIELDS:
        text = answer[key]
        require(isinstance(text, str) and text.strip() and len(text) <= 500 and '\0' not in text)
    raw = answer['scales']
    require(isinstance(raw, dict) and raw.keys() == ROLES.keys())
    require(all(isinstance(v, str) and re.fullmatch(r'[01]\.[0-9]{2}', v) for v in raw.values()))
    scales = {key: float(raw[key]) for key in ROLES}
    return scales, ota.bind(table, scales)


def acquire(table, scales, bound, simulate):
    if not simulate:
        matches = [k for k, v in ota.record('review/proposals.json').items() if v == scales]
        require(len(matches) == 1 and matches[0] in ota.ROUNDS)
        return export_ota.recorded(matches[0])
    version = subprocess.run(['ngspice', '-v'], capture_output=True, text=True, timeout=10, check=True).stdout
    require('ngspice' in version.lower())
    return export_ota.packet(table, scales, ota.simulate(bound, False), version, secrets.token_hex(16))


def feedback(payload, evidence, settings, table):
    """Project only typed settings and verified rounded margins. Never copy proposal prose."""
    require(evidence['proposal_id'] == export_ota.proposal_id(table, settings))
    require(evidence['design_id'] == export_ota.digest(ota.load('source/circuit.sp')))
    require(evidence['fixture_id'] == export_ota.digest(ota.load('source/testbench.sp')))
    spec = ota.measurements.load_contract(ota.OTA / 'source/limits.json')
    summary = ota.measurements.summarize_bound(spec, payload, evidence)
    require(summary['status'] in ('within_limits', 'violations', 'inconclusive'))
    require(spec['conditions'] == ['nominal'] and spec['metrics'].keys() == LABELS.keys())
    point = {row['metric']: Decimal(row['value']) for row in csv.DictReader(payload.decode().splitlines())}
    limits = spec['metrics']
    lines = ['Nominal result at ' + ', '.join(f'{key}={settings[key]:.2f}' for key in ROLES) + ':']
    for key, label in LABELS.items():
        metric = limits[key]
        value = point[key]
        slack = ota.measurements.signed_margin(metric, value)
        verdict = ota.measurements.classify(metric, value, Decimal(evidence['absolute_error'][key]))
        unit = '%' if metric['margin'] == 'percent' else metric['unit']
        amount = f'{slack:+.1f} {unit}' if abs(slack) >= Decimal('0.1') else f'within 0.1 {unit} of limit'
        lines.append(f"- {label} ({metric['bound']}): {verdict}, {amount}")
    lines.append('Signed margins are rounded. Positive is better. Percentages are relative to the limit. '
                 'An inconclusive result is not a pass. No corner qualification.')
    return '\n'.join(lines)


def draft(number, request_id, result):
    if number == 3:
        return '# Final nominal feedback\n\n' + result + '\n\nBudget exhausted. No further proposal.\n'
    lines = [ota.load('levels/L3.md').strip(), '', f'## Round {number} of 2', '',
             'All scales refer to the original 1.00 baseline, never the previous setting. Hold all else fixed.']
    for key, spec in controls().items():
        lines.append(f"- {key}: {ROLES[key][0]}, {spec['min']:.2f} to {spec['max']:.2f}, step {spec['step']:.2f}.")
    lines.extend(['', result, '', 'Meet all four constraints first, then trade supply power against transistor '
                  'gate area (excludes compensation capacitance and routing). '
                  'Return one JSON object, no extra fields, code or netlist:',
                  f'- format: "ota-proposal-1"; request_id: "{request_id}"; round: {number} (integer).',
                  '- scales: object with all three named controls as two-decimal strings.',
                  '- expected_effect, risk, local_check: one nonempty string each, up to 500 characters. '
                  'Explain the physics, a competing effect and a discriminating owner-side check.', ''])
    return '\n'.join(lines)


def history(recipient, number):
    # Conservatively group all nominal settings. Only margin forms may cross here.
    forms = {k: ['margin'] for k in LABELS}
    return {'format': 'history-2', 'recipient': recipient, 'facts': {k: [] for k in LABELS},
            'prior': forms if number > 1 else {}, 'proposed': forms,
            'protected': {k: ['observation', 'target'] for k in LABELS}}


def snapshot(root, number, request_id):
    """Detect changed inputs, earlier receipts and drafts; not a signature or a lock service."""
    paths = [root / 'session.json', root / 'policy.json', root / 'baseline.csv', root / 'baseline.json']
    for i in range(number):
        stage = root / STAGES[i]
        paths.extend([stage / 'candidate.md', stage / 'context.json'])
        if i < number - 1:
            paths.extend(stage / name for name in ('pending.json', 'attempt.json', 'readings.csv', 'evidence.json'))
    material = [number, request_id, [ota.load(path) for path in INPUTS],
                [hashlib.sha256(path.read_bytes()).hexdigest() for path in paths]]
    return export_ota.digest(json.dumps(material))


def prepare(root, number, result):
    stage = root / STAGES[number-1]
    stage.mkdir(mode=0o700)
    session = policy.read_object(root / 'session.json')
    request_id = secrets.token_hex(16)
    candidate = draft(number, request_id, result).encode()
    context = history(session['recipient'], number)
    require(not policy.history_problems(context))
    (stage / 'candidate.md').write_bytes(candidate)
    write_json(stage / 'context.json', context)
    write_json(stage / 'pending.json', {'request_id': request_id, 'snapshot': snapshot(root, number, request_id)})
    return STAGES[number-1]


def start(root, recipient, mode, simulate=False):
    require(mode in ('recorded', 'live', 'no-fixture') and re.fullmatch('[a-zA-Z0-9_-]{1,64}', recipient))
    require(simulate == (mode == 'live'))
    root.mkdir(mode=0o700, exist_ok=False)
    if mode == 'no-fixture':
        (root / 'plan.md').write_text(
            '# Owner characterization plan (no measurements)\n\n'
            'Confirm port polarity, reference, approved models, bias, rail, temperature and load range. '
            'Specify the follower connection and external load separately. Agree on a DC bias check, '
            'low-frequency loop gain, first falling unity crossing, unwrapped phase margin and total '
            'supply power. Freeze units and limits. Review the fixture before running it locally. '
            'No task or feasibility verdict until the baseline is verified.\n', encoding='utf-8')
        return 'plan_only'
    plan = ota.record('review/exchange-policy.json')
    require(not policy.policy_problems(plan))
    table = controls()
    baseline = {key: 1.0 for key in table}
    payload, evidence = acquire(table, baseline, ota.bind(table, baseline), simulate)
    result = feedback(payload, evidence, baseline, table)
    write_json(root / 'session.json', {'recipient': recipient, 'mode': mode})
    write_json(root / 'policy.json', plan)
    (root / 'baseline.csv').write_bytes(payload)
    write_json(root / 'baseline.json', evidence)
    return prepare(root, 1, result)


def reviewed(root, review):
    """Check the current draft against the whole session, including prior evidence."""
    number = max((i for i, name in enumerate(STAGES, 1) if (root / name).exists()), default=0)
    require(number > 0)
    stage = root / STAGES[number-1]
    require(not (stage / 'attempt.json').exists())
    pending = policy.read_object(stage / 'pending.json')
    request_id = pending['request_id']
    require(snapshot(root, number, request_id) == pending['snapshot'])
    plan = policy.read_object(root / 'policy.json')
    context = policy.read_object(stage / 'context.json')
    require(not policy.policy_problems(plan) and not policy.history_problems(context))
    binding = policy.fingerprint(plan, (stage / 'candidate.md').read_bytes(), context)
    decision = policy.read_object(review)
    require(decision.get('format') == 'review-1' and decision.get('binding') == binding)
    fields = {k: v for k, v in decision.items() if k not in ('format', 'binding')}
    require(policy.review_status(fields) == 'human_review')
    return number, stage, pending, decision


def step(root, proposal, review, confirmed, simulate):
    number, stage, pending, decision = reviewed(root, review)
    require(number in (1, 2) and confirmed == decision['binding'])
    session = policy.read_object(root / 'session.json')
    require(session['mode'] == ('live' if simulate else 'recorded'))
    request_id = pending['request_id']
    require(proposal.stat().st_size <= 32768)
    answer = policy.read_object(proposal)
    table = controls()
    scales, bound = validate_proposal(answer, number, request_id, table)
    # Reserve before executing. A failed acquisition consumes the attempt and stops the session.
    write_json(stage / 'attempt.json', {'confirmed_shared': confirmed, 'decision': decision, 'proposal': answer})
    payload, evidence = acquire(table, scales, bound, simulate)
    require(evidence['model_id'] == policy.read_object(root / 'baseline.json')['model_id'])
    result = feedback(payload, evidence, scales, table)
    require(snapshot(root, number, request_id) == pending['snapshot'])
    (stage / 'readings.csv').write_bytes(payload)
    write_json(stage / 'evidence.json', evidence)
    return prepare(root, number + 1, result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    init = commands.add_parser('start')
    init.add_argument('workspace', type=Path)
    init.add_argument('--recipient', required=True, help='fresh synthetic recipient code')
    init.add_argument('--mode', choices=['no-fixture', 'recorded', 'live'], required=True)
    init.add_argument('--simulate', action='store_true', help='run the baseline; required only in live mode')
    check = commands.add_parser('check', help='check the latest draft and decision before human review')
    check.add_argument('workspace', type=Path)
    check.add_argument('--review', type=Path, required=True)
    advance = commands.add_parser('step')
    advance.add_argument('workspace', type=Path)
    advance.add_argument('--proposal', type=Path, required=True)
    advance.add_argument('--review', type=Path, required=True)
    advance.add_argument('--confirm-shared', required=True, help='binding already approved and shared by a human')
    advance.add_argument('--simulate', action='store_true', help='run the bundled ngspice fixture in live mode')
    args = parser.parse_args()
    try:
        root = args.workspace.resolve()
        require(not root.is_relative_to(ota.OTA.parents[1]))
        if args.action == 'start':
            result = start(root, args.recipient, args.mode, args.simulate)
        elif args.action == 'check':
            reviewed(root, args.review)
            result = 'human_review'
        else:
            result = step(root, args.proposal, args.review, args.confirm_shared, args.simulate)
    except (OSError, ValueError, TypeError, KeyError, DecimalException, RecursionError, subprocess.SubprocessError):
        parser.error('withhold: check private session, approvals, proposal, budget and simulation evidence')
    print(f'{result}: owner only; no approval or transmission performed.')


if __name__ == '__main__':
    main()
