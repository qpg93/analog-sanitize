import json
import unittest

from tools.check_layout import REVIEW, measure


def load(name):
    return json.loads((REVIEW / (name + '.json')).read_text(encoding='utf-8'))


class LayoutTests(unittest.TestCase):
    def test_legal_is_not_equivalent_to_matched(self):
        for name, distance in [('segregated', 4), ('interleaved', 0)]:
            scores = measure(load(name))
            self.assertEqual(scores['M1/M2']['centroid_distance_sites'], distance)
            self.assertEqual(scores['M3/M4']['centroid_distance_sites'], 0)

    def test_invalid_coverage_and_site_types(self):
        for invalid in (None, 'M1.7', 'M3.2', ['M3.1', 'M3.2'], False):
            grid = load('interleaved')
            grid[0][0] = invalid
            with self.assertRaises(ValueError):
                measure(grid)
        grid = load('interleaved')
        grid[0][0], grid[3][0] = grid[3][0], grid[0][0]
        with self.assertRaisesRegex(ValueError, 'type band'):
            measure(grid)
        with self.assertRaisesRegex(ValueError, 'row count'):
            measure(grid[1:])

    def test_solver_view_matches_device_inventory_without_key(self):
        brief = (REVIEW.parent / 'brief.md').read_text(encoding='utf-8')
        for name, device in load('profile')['devices'].items():
            self.assertRegex(brief, rf"(?m)^{name} .* {device['type']}_UNIT M={device['units']}$")
        for hint in ('interleaved', 'centroid_distance', 'review/', 'M1/M2', 'M3/M4'):
            self.assertNotIn(hint, brief)
