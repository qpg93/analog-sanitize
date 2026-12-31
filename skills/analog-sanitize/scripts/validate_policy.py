#!/usr/bin/env python3
"""Validate a local disclosure plan and, optionally, a separate review record."""

import argparse
import json
import sys
from pathlib import Path

# Last level at which the representation of an ORIGINAL fact is admissible.
# Omission and explicit removal are always permitted, unless the task needs it.
LIMITS = {
    'identity': {},
    'function': {'exact': 3, 'generic': 4},
    'architecture': {'exact': 2, 'generalize': 3},
    'topology': {'retain': 2, 'abstract': 3},
    'hierarchy': {'retain': 2, 'abstract': 3},
    'process': {'retain': 1, 'generic': 2},
    'dimensions': {'retain': 1, 'symbolic': 2, 'relative': 3},
    'supply': {'retain': 1, 'qualitative': 4},
    'controls': {'device_roles': 3, 'functional': 4},
    'operating_point': {'retain': 1, 'qualitative': 4},
    'specifications': {'exact': 3, 'margin_only': 4, 'range': 4},
    'response': {'measured': 3, 'normalized': 4, 'qualitative': 4},
    'layout': {'groups': 3, 'challenge': 4},
}
TASKS = {'analysis', 'behavioral', 'sizing', 'layout'}


def require(condition):
    if not condition:
        raise ValueError('invalid record')


def unique_object(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def read_object(path):
    obj = json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=unique_object)
    require(isinstance(obj, dict))
    return obj


def field_set(names):
    require(isinstance(names, list) and len(names) == len(set(names)))
    require(set(names) <= LIMITS.keys())
    return set(names)


def policy_problems(policy):
    """Return only fixed reason codes, never input fields or values."""
    required = {'task', 'purpose', 'level', 'fields'}
    require(required <= policy.keys() <= required | {'exclude', 'requires'})
    require(policy['level'] in ('L1', 'L2', 'L3', 'L4'))
    require(policy['purpose'] in ('assistance', 'evaluation') and policy['task'] in TASKS)
    level = int(policy['level'][1])
    fields = policy['fields']
    require(isinstance(fields, dict) and fields.keys() <= LIMITS.keys())
    exclude = field_set(policy.get('exclude', []))
    needed = field_set(policy.get('requires', []))
    if policy['task'] == 'sizing':
        needed.update(('controls', 'specifications'))
    problems = set()
    exposed = set()
    for name, method in fields.items():
        if method == 'remove':
            continue
        require(method in LIMITS[name])
        exposed.add(name)
        if level > LIMITS[name][method]:
            problems.add('level_exceeded')
    if exposed & exclude:
        problems.add('explicit_exclusion')
    if needed - (exposed - exclude):
        problems.add('missing_required_field')
    if not exposed:
        problems.add('empty_plan')
    return problems


def review_status(review):
    require(review.keys() == {'privacy', 'utility', 'release_status'})
    for axis in ('privacy', 'utility'):
        entry = review[axis]
        require(isinstance(entry, dict) and entry.keys() == {'status', 'findings'})
        require(entry['status'] in ('pass', 'fail', 'incomplete'))
        issues = entry['findings']
        require(isinstance(issues, list) and all(isinstance(x, str) and x.strip() for x in issues))
        require(bool(issues) == (entry['status'] != 'pass'))
    if review['privacy']['status'] == 'fail':
        status = 'blocked'
    elif any(review[key]['status'] != 'pass' for key in ('privacy', 'utility')):
        status = 'needs_revision'
    else:
        status = 'human_review'
    require(review['release_status'] == status)
    return status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('policy', type=Path)
    parser.add_argument('--review', type=Path, help='local privacy and utility record')
    args = parser.parse_args()
    try:
        problems = policy_problems(read_object(args.policy))
        status = review_status(read_object(args.review)) if args.review else 'plan_only'
    except (OSError, ValueError, TypeError, RecursionError):
        print('Invalid or unreadable local record. Check field names and status consistency.', file=sys.stderr)
        return 2
    if problems:
        print('blocked:', ', '.join(sorted(problems)))
        return 1
    print(status + ': no content inspection or release approval performed.')
    return int(status not in ('plan_only', 'human_review'))


if __name__ == '__main__':
    sys.exit(main())
