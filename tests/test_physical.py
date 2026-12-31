"""Exercise evidence parsing without requiring an installed PDK."""

import unittest

from tools import physical_pair as pair


class PhysicalTests(unittest.TestCase):
    def test_caps_need_each_terminal(self):
        good = 'C0 DA S 1f\nC1 DB S 1f\nC2 GA GB 0.1f'
        self.assertEqual(pair.caps(good)['GA'], 0.1)
        for bad in ('', good + '\nC0 GA DB 1f', good.replace('DA', 'DB'),
                    good.replace('1f', '-1f'), good.replace('1f', '1p')):
            with self.assertRaises(ValueError):
                pair.caps(bad)

    def test_lvs_needs_dimensions_and_final_verdict(self):
        success = 'Device classes pair and pair are equivalent.\nFinal result: Circuits match uniquely.'
        cell = ''.join(f'X{i} A B C D sg13_lv_nmos l=0.3u w=1u as=0\n' for i in range(6))
        self.assertTrue(pair.lvs_passed(success, cell))
        self.assertFalse(pair.lvs_passed(success + '\nProperty errors', cell))
        self.assertFalse(pair.lvs_passed(success, cell.replace('w=1u', 'w=2u')))
        self.assertFalse(pair.lvs_passed('Netlists match uniquely.', cell))

    def test_reflection_is_not_guard_continuity(self):
        wire = 'RECT m1 -20 0 20 10\n'
        self.assertTrue(pair.geometry(wire)['mirrored_routes'])
        self.assertFalse(pair.geometry(wire)['guard'])
        self.assertFalse(pair.geometry(wire * 2 + 'RECT m1 0 10 20 20')['mirrored_routes'])
        self.assertFalse(any(pair.geometry('').values()))
