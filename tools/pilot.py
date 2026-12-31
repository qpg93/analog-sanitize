"""Check an owner-only industrial pilot ledger. Never inspect a design or authorize release."""

import argparse
import importlib
import json
import re
from pathlib import Path

policy = importlib.import_module('skills.analog-sanitize.scripts.validate_policy')
GATES = ('permission', 'unseen', 'privacy', 'utility', 'human_approval', 'owner_verification')
ROLES = ('author', 'privacy_reviewer', 'utility_reviewer', 'owner')


def opaque(value):
    return isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,64}', value)


def fingerprint(value):
    return isinstance(value, str) and re.fullmatch('[0-9a-f]{64}', value)


def summarize(plan, ledger):
    """Account for every preregistered decision, including failures and absent evidence."""
    require = policy.require
    require(plan.keys() == {'protocol', 'trials'} and plan['protocol'] == 'pilot-1')
    require(isinstance(plan['trials'], dict) and plan['trials'])
    require(ledger.keys() == {'protocol', 'trials'} and ledger['protocol'] == plan['protocol'])
    rows = ledger['trials']
    require(isinstance(rows, dict) and rows.keys() <= plan['trials'].keys())
    counts = {g: {'fail': 0, 'incomplete': 0} for g in GATES}
    evidence = set()
    for name, expected in plan['trials'].items():
        require(opaque(name) and isinstance(expected, dict))
        require(expected.keys() == {'task', 'binding'} and expected['task'] in policy.TASKS)
        require(fingerprint(expected['binding']))
        if name not in rows:
            for gate in GATES:
                counts[gate]['incomplete'] += 1
            continue
        row = rows[name]
        require(isinstance(row, dict) and row.keys() == {'task', 'binding', 'roles', 'gates', 'receipt'})
        require(row['binding'] == expected['binding'] and row['task'] == expected['task'])
        roles = row['roles']
        require(isinstance(roles, dict) and roles.keys() == set(ROLES))
        require(all(map(opaque, roles.values())) and len({r.casefold() for r in roles.values()}) == len(ROLES))
        gates = row['gates']
        require(isinstance(gates, dict) and gates.keys() == set(GATES))
        for gate, status in gates.items():
            require(status in ('pass', 'fail', 'incomplete'))
            if status != 'pass':
                counts[gate][status] += 1
        receipt = row['receipt']
        if receipt is None:
            require(gates['owner_verification'] != 'pass')
        else:
            require(fingerprint(receipt) and receipt not in evidence and receipt != row['binding'])
            evidence.add(receipt)
    complete = not any(sum(statuses.values()) for statuses in counts.values())
    return {'planned': len(plan['trials']), 'missing': len(plan['trials']) - len(rows),
            'exceptions': counts, 'status': 'owner_review_only' if complete else 'withhold'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    parser.add_argument('ledger', type=Path)
    args = parser.parse_args()
    try:
        report = summarize(policy.read_object(args.plan), policy.read_object(args.ledger))
    except (OSError, ValueError, TypeError, RecursionError):
        parser.error('invalid, stale or inconsistent pilot record; withhold')
    print(json.dumps(report, indent=2))
    return int(report['status'] != 'owner_review_only')


if __name__ == '__main__':
    raise SystemExit(main())
