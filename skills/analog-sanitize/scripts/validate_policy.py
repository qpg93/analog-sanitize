#!/usr/bin/env python3
"""Validate a local disclosure plan and, optionally, a separate review record."""

import argparse
import hashlib
import json
import re
import sys
import unicodedata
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
    require(policy.get('format') == 'policy-1')
    required = {'format', 'task', 'purpose', 'level', 'fields'}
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


def fact_key(name):
    require(isinstance(name, str))
    key = unicodedata.normalize('NFKC', name).strip().casefold()
    require(re.fullmatch('[a-z][a-z0-9_.-]{0,95}', key))
    return key


def fact_registry(facts):
    require(isinstance(facts, dict))
    index = {}
    for fact, aliases in facts.items():
        require(fact_key(fact) == fact and isinstance(aliases, list))
        for name in [fact, *aliases]:
            key = fact_key(name)
            require(key not in index)
            index[key] = fact
    return index


def history_problems(context):
    """Check declared combinations, not natural-language content or past recipients."""
    fields = {'format', 'recipient', 'prior', 'proposed', 'protected'}
    registry = None
    if context.get('format') == 'history-2':
        require(context.keys() == fields | {'facts'})
        registry = fact_registry(context['facts'])
    else:
        require(context.get('format') == 'history-1' and context.keys() == fields)
    require(isinstance(context['recipient'], str) and context['recipient'].strip())
    names = {'observation', 'target', 'margin'}
    facts, protected = {}, {}
    for section in ('prior', 'proposed', 'protected'):
        records = context[section]
        require(isinstance(records, dict))
        for key, forms in records.items():
            require(key.strip() and isinstance(forms, list) and forms)
            require(len(set(forms)) == len(forms) and set(forms) <= names)
            if registry is not None:
                key = registry.get(fact_key(key))
                require(key is not None)
            target = protected if section == 'protected' else facts
            target.setdefault(key, set()).update(forms)
    for key, hidden in protected.items():
        visible = facts.get(key, set())
        if visible.intersection(hidden) or len(visible) >= 2:
            return {'cumulative_disclosure'}
    return set()


def fingerprint(plan, candidate, context):
    require(candidate.strip() and b'\0' not in candidate)
    candidate.decode('utf-8')
    material = {'format': 1, 'policy': plan, 'context': context,
                'candidate': hashlib.sha256(candidate).hexdigest()}
    return hashlib.sha256(json.dumps(material, sort_keys=True, allow_nan=False).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('policy', type=Path)
    parser.add_argument('--candidate', type=Path, help='exact single-file handoff')
    parser.add_argument('--context', type=Path, help='private recipient and cumulative disclosure ledger')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--review', type=Path, help='bound local decision record')
    mode.add_argument('--fingerprint', action='store_true', help='print the review input ID only')
    args = parser.parse_args()
    supplied = (bool(args.candidate), bool(args.context), bool(args.review or args.fingerprint))
    if any(supplied) and not all(supplied):
        parser.error('supply --candidate and --context together with --fingerprint or --review')
    status = 'plan_only'
    try:
        plan = read_object(args.policy)
        problems = policy_problems(plan)
        if args.candidate:
            context = read_object(args.context)
            problems.update(history_problems(context))
            binding = fingerprint(plan, args.candidate.read_bytes(), context)
            if args.review:
                record = read_object(args.review)
                require(record.pop('format', None) == 'review-1')
                if record.pop('binding', None) != binding:
                    problems.add('missing_or_stale_review')
                status = review_status(record)
    except (OSError, ValueError, TypeError, RecursionError):
        print('Invalid or unreadable local record. Check field names and status consistency.', file=sys.stderr)
        return 2
    if problems:
        print('blocked:', ', '.join(sorted(problems)))
        return 1
    if args.fingerprint:
        print(binding)
    else:
        print(status + ': no content inspection or release approval performed.')
    return int(status not in ('plan_only', 'human_review'))


if __name__ == '__main__':
    sys.exit(main())
