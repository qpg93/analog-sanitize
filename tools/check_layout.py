"""Owner-side geometric checks for the synthetic 6 by 4 placement exercise."""

import argparse
import json
import math
import sys
from pathlib import Path

REVIEW = Path(__file__).resolve().parents[1] / 'examples/layout/review'


def measure(grid):
    profile = json.loads((REVIEW / 'profile.json').read_text(encoding='utf-8'))
    width, rows = profile['columns'], profile['rows']
    groups = {name: [] for name in profile['devices']}
    pending = {f'{name}.{i}': name for name, device in profile['devices'].items()
               for i in range(1, device['units'] + 1)}
    if not isinstance(grid, list) or len(grid) != len(rows):
        raise ValueError('wrong row count')
    for y, row in enumerate(grid):
        if not isinstance(row, list) or len(row) != width:
            raise ValueError('wrong column count')
        for x, label in enumerate(row):
            if label is None:
                continue
            if not isinstance(label, str) or label not in pending:
                raise ValueError('unknown, repeated or overlapping unit')
            group = pending.pop(label)
            if profile['devices'][group]['type'] != rows[y]:
                raise ValueError('unit in wrong type band')
            groups[group].append((x, y))
    if pending:
        raise ValueError('missing units')

    def centroid(group):
        points = groups[group]
        return tuple(sum(axis) / len(points) for axis in zip(*points))

    def edges(group):
        return sum(x in (0, width - 1) or y in (0, len(rows) - 1) for x, y in groups[group])

    return {f'{left}/{right}': {
        'centroid_distance_sites': math.dist(centroid(left), centroid(right)),
        'edge_unit_imbalance': abs(edges(left) - edges(right)),
    } for left, right in profile['pairs']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('placement', type=Path, help='JSON matrix of instance.unit strings or nulls')
    args = parser.parse_args()
    try:
        grid = json.loads(args.placement.read_text(encoding='utf-8'))
    except (OSError, ValueError, RecursionError):
        print('Unreadable JSON placement.', file=sys.stderr)
        return 2
    try:
        scores = measure(grid)
    except ValueError as exc:
        print(f'Illegal grid: {exc}', file=sys.stderr)
        return 1
    print(json.dumps({'legal_grid': True, 'pair_metrics': scores}, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
