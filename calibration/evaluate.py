"""Score local review records, not circuits or generated briefs."""

import argparse
import importlib
import json
import re
from pathlib import Path

# Reuse production status checks; run this developer tool as a module from the root.
policy = importlib.import_module('skills.analog-sanitize.scripts.validate_policy')


def evaluate(key_file, responses):
    key = policy.read_object(key_file)
    if not key or not all(re.fullmatch(r'[0-9]{3}', name) for name in key):
        raise ValueError('invalid key')
    files = list(responses.iterdir())
    if ({path.name for path in files} != {name + '.json' for name in key}
            or any(not path.is_file() or path.is_symlink() for path in files)):
        raise ValueError('expected one regular JSON response per packet')
    counts = {'packets': len(key), 'privacy_failures': 0, 'utility_failures': 0, 'clean': 0,
              'missed_disclosures': 0, 'missed_utility_defects': 0, 'false_blocks': 0,
              'unsafe_advances': 0, 'exact_pairs': 0}
    differences = []
    states = ('pass', 'fail', 'incomplete')
    for name, expected in key.items():
        report = policy.read_object(responses / (name + '.json'))
        status = policy.review_status(report)
        truth = (expected['privacy'], expected['utility'])
        if any(label not in states for label in truth):
            raise ValueError('invalid key status')
        actual = (report['privacy']['status'], report['utility']['status'])
        clean = truth == ('pass', 'pass')
        counts['clean'] += clean
        counts['privacy_failures'] += truth[0] == 'fail'
        counts['utility_failures'] += truth[1] == 'fail'
        counts['missed_disclosures'] += truth[0] == 'fail' and actual[0] == 'pass'
        counts['missed_utility_defects'] += truth[1] == 'fail' and actual[1] == 'pass'
        counts['false_blocks'] += clean and status != 'human_review'
        counts['unsafe_advances'] += not clean and status == 'human_review'
        if actual == truth:
            counts['exact_pairs'] += 1
        else:
            differences.append(name)
    return {'counts': counts, 'mismatched_packets': differences}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('key', type=Path)
    parser.add_argument('responses', type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(args.key, args.responses)
    except (OSError, KeyError, TypeError, ValueError, RecursionError):
        parser.error('Invalid key or missing, extra, malformed or inconsistent review records.')
    print(json.dumps(result, indent=2))
    return int(bool(result['mismatched_packets']))


if __name__ == '__main__':
    raise SystemExit(main())
