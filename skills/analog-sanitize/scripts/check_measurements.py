#!/usr/bin/env python3
"""Check a local measurement CSV against a declared coverage and unit contract."""

import argparse
import csv
import hashlib
import io
import json
import re
import sys
from decimal import Decimal, DecimalException
from pathlib import Path

HEADER = ['condition', 'metric', 'unit', 'status', 'value']
BOUND_HEADER = ['design_id', 'proposal_id', 'simulation_id', *HEADER]
IDS = {'design_id', 'proposal_id', 'fixture_id', 'model_id'}


def unique_object(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError('duplicate key')
    return obj


def text(value):
    return isinstance(value, str) and value.strip() == value and bool(value)


def check_contract(spec):
    if (not isinstance(spec, dict) or spec.keys() != {'format', 'conditions', 'metrics'}
            or spec['format'] != 'measurements-1'):
        raise ValueError('expected a versioned condition list and metric definitions')
    conditions, metrics = spec['conditions'], spec['metrics']
    if not isinstance(conditions, list) or not conditions or not all(map(text, conditions)):
        raise ValueError('invalid conditions')
    if len(set(conditions)) != len(conditions) or not isinstance(metrics, dict) or not metrics:
        raise ValueError('empty or ambiguous coverage')
    for name, metric in metrics.items():
        fields = {'definition', 'unit', 'bound', 'limit', 'margin'}
        if not text(name) or not isinstance(metric, dict) or not fields <= metric.keys() <= fields | {'positive'}:
            raise ValueError('invalid metric')
        if not isinstance(metric.get('positive', False), bool):
            raise ValueError('invalid domain')
        if not text(metric['unit']) or not text(metric['definition']):
            raise ValueError('missing measurement definition')
        if metric['bound'] not in ('min', 'max') or metric['margin'] not in ('difference', 'percent'):
            raise ValueError('invalid comparison')
        limit = metric['limit']
        if not isinstance(limit, Decimal) or not limit.is_finite():
            raise ValueError('invalid limit')
        if metric['margin'] == 'percent' and (limit <= 0 or metric['unit'] in ('dB', 'deg')):
            raise ValueError('use differences for logarithmic/angular or nonpositive limits')


def load_contract(contract):
    spec = json.loads(contract.read_text(encoding='utf-8-sig'), object_pairs_hook=unique_object,
                      parse_int=Decimal, parse_float=Decimal)
    check_contract(spec)
    return spec


def signed_margin(metric, value):
    if not value.is_finite() or (metric.get('positive') and value <= 0):
        raise ValueError('measurement outside declared domain')
    limit = metric['limit']
    slack = value - limit if metric['bound'] == 'min' else limit - value
    return slack * 100 / limit if metric['margin'] == 'percent' else slack


def evidence_binding(spec, metadata, payload):
    """Change detector for trusted exporters. Numeric limits alone may be rescored."""
    definitions = {name: {k: v for k, v in metric.items() if k != 'limit'}
                   for name, metric in spec['metrics'].items()}
    data = [metadata, definitions, hashlib.sha256(payload).hexdigest()]
    return hashlib.sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()


def check_evidence(spec, record, payload):
    if not isinstance(record, dict) or record.keys() != IDS | {'format', 'simulations', 'absolute_error', 'binding'}:
        raise ValueError('invalid evidence fields')
    metadata = dict(record)
    binding = metadata.pop('binding')
    if record['format'] != 'evidence-1' or binding != evidence_binding(spec, metadata, payload):
        raise ValueError('missing or stale evidence')
    runs, errors = record['simulations'], record['absolute_error']
    if not isinstance(runs, dict) or set(runs) != set(spec['conditions']):
        raise ValueError('invalid simulation coverage')
    for value in [record[k] for k in IDS] + list(runs.values()):
        if not isinstance(value, str) or not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}', value):
            raise ValueError('invalid revision ID')
    if len(set(runs.values())) != len(runs):
        raise ValueError('reused simulation ID')
    if not isinstance(errors, dict) or errors.keys() != spec['metrics'].keys():
        raise ValueError('missing error bounds')
    for raw in errors.values():
        if not text(raw) or not re.fullmatch(r'[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]{1,3})?', raw):
            raise ValueError('invalid error bound')


def classify(metric, value, error):
    """Compare the entire declared measurement interval, not its rounded center."""
    slack = value - metric['limit'] if metric['bound'] == 'min' else metric['limit'] - value
    if slack < -error:
        return 'miss'
    if slack < error or (metric.get('positive') and value <= error):
        return 'inconclusive'
    return 'pass'


def summarize(contract, readings, evidence=None):
    spec = load_contract(contract)
    if evidence is None:
        with readings.open(encoding='utf-8-sig', newline='') as stream:
            return summarize_rows(spec, stream, None)
    record = json.loads(evidence.read_text(encoding='utf-8-sig'), object_pairs_hook=unique_object)
    return summarize_bound(spec, readings.read_bytes(), record)


def summarize_bound(spec, payload, record):
    check_evidence(spec, record, payload)
    with io.StringIO(payload.decode('utf-8-sig'), newline='') as stream:
        return summarize_rows(spec, stream, record)


def summarize_rows(spec, stream, record):
    metrics = spec['metrics']
    seen = set()
    failed = 0
    worst = {}
    decisions = set()
    rows = csv.reader(stream, strict=True)
    if next(rows, None) != (BOUND_HEADER if record else HEADER):
        raise ValueError('unsupported CSV header')
    for row in rows:
        if record:
            design, proposal, simulation, condition, name, unit, status, raw = row
            if (design != record['design_id'] or proposal != record['proposal_id']
                    or simulation != record['simulations'].get(condition)):
                raise ValueError('mixed or unknown measurement source')
        else:
            condition, name, unit, status, raw = row
        key = (condition, name)
        if condition not in spec['conditions'] or name not in metrics or key in seen:
            raise ValueError('unknown or repeated result')
        seen.add(key)
        metric = metrics[name]
        if unit != metric['unit']:
            raise ValueError('unit mismatch')
        if status == 'failed' and raw == '':
            failed += 1
            continue
        if status != 'ok' or not raw or not raw.isascii() or '_' in raw:
            raise ValueError('invalid status or value')
        value = Decimal(raw)
        slack = signed_margin(metric, value)
        if record:
            decisions.add(classify(metric, value, Decimal(record['absolute_error'][name])))
        worst[name] = min(slack, worst.get(name, slack))

    expected = len(metrics) * len(spec['conditions'])
    missing = expected - len(seen)
    result = {'expected': expected, 'measured': len(seen) - failed, 'failed': failed,
              'missing': missing, 'status': 'incomplete'}
    if record:
        result['evidence'] = 'bound'
    if not (missing or failed):
        if not record:
            result['status'] = 'within_limits' if min(worst.values()) >= 0 else 'violations'
        elif 'miss' in decisions:
            result['status'] = 'violations'
        elif 'inconclusive' in decisions:
            result['status'] = 'inconclusive'
        else:
            result['status'] = 'within_limits'
        # Order by contract; avoid echoing original condition and metric identifiers.
        result['margins'] = [str(worst[name]) for name in metrics]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('contract', type=Path, help='private JSON measurement definitions')
    parser.add_argument('readings', type=Path, help='CSV for one fixed design point')
    parser.add_argument('--evidence', type=Path, help='private evidence-1 record; requires a bound CSV')
    args = parser.parse_args()
    try:
        result = summarize(args.contract, args.readings, args.evidence)
    except (OSError, ValueError, TypeError, csv.Error, DecimalException, RecursionError):
        print('Invalid contract or unsupported measurement CSV. Check units, coverage and format.',
              file=sys.stderr)
        return 2
    print(json.dumps(result))
    return int(result['status'] != 'within_limits')


if __name__ == '__main__':
    sys.exit(main())
