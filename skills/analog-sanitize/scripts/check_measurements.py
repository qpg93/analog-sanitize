#!/usr/bin/env python3
"""Check a local measurement CSV against a declared coverage and unit contract."""

import argparse
import csv
import json
import sys
from decimal import Decimal, DecimalException
from pathlib import Path

HEADER = ['condition', 'metric', 'unit', 'status', 'value']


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


def summarize(contract, readings):
    spec = load_contract(contract)
    metrics = spec['metrics']
    seen = set()
    failed = 0
    worst = {}
    with readings.open(encoding='utf-8-sig', newline='') as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, None) != HEADER:
            raise ValueError('unsupported CSV header')
        for row in rows:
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
            slack = signed_margin(metric, Decimal(raw))
            worst[name] = min(slack, worst.get(name, slack))

    expected = len(metrics) * len(spec['conditions'])
    missing = expected - len(seen)
    result = {'expected': expected, 'measured': len(seen) - failed, 'failed': failed,
              'missing': missing, 'status': 'incomplete'}
    if not (missing or failed):
        result['status'] = 'within_limits' if min(worst.values()) >= 0 else 'violations'
        # Order by contract; avoid echoing original condition and metric identifiers.
        result['margins'] = [str(worst[name]) for name in metrics]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('contract', type=Path, help='private JSON measurement definitions')
    parser.add_argument('readings', type=Path, help='CSV for one fixed design point')
    args = parser.parse_args()
    try:
        result = summarize(args.contract, args.readings)
    except (OSError, ValueError, csv.Error, DecimalException, RecursionError):
        print('Invalid contract or unsupported measurement CSV. Check units, coverage and format.',
              file=sys.stderr)
        return 2
    print(json.dumps(result))
    return int(result['status'] != 'within_limits')


if __name__ == '__main__':
    sys.exit(main())
