"""Regression checks for the opt-in corner experiment without launching SPICE."""

import json
import unittest

from tools import robust_ota as lab


class RobustTests(unittest.TestCase):
    def setUp(self):
        self.controls = json.loads(lab.ota.load('review/controls.json'))
        self.proposal = json.loads(lab.ota.load('review/proposals.json'))['round_2']
        self.bound = lab.ota.bind(self.controls, self.proposal)
        self.point = json.loads(lab.ota.load('source/characterization.json'))['round_2']

    def test_corner_and_operating_point_instrumentation(self):
        deck = lab.deck(self.bound, lab.CORNERS[3])
        for term in ('kp=90u', 'kp=45u', 'Vrail vp 0 1.71', '.temp 85', 'Cload y 0 2.2p',
                     'headroom_v', 'gm_id', 'vdsat_v', 'intrinsic_gain'):
            self.assertIn(term, deck)
        self.assertNotIn('.include', deck)
        self.assertEqual(lab.variation(17, 3), lab.variation(17, 3))
        self.assertNotEqual(lab.variation(17, 3), lab.variation(18, 3))

    def test_heavy_load_and_missing_draw(self):
        def simulate(bound, case):
            if case.name == 'draw_0':
                raise ValueError('no convergence')
            if case.name == 'heavy':
                return dict(self.point, phase_margin_deg=54.17947), {}
            return self.point, {}

        report = lab.evaluate(self.bound, lab.LOADS, lab.variation(1, 3), simulate)
        self.assertAlmostEqual(report['worst_margins']['phase_deg'], -.82053)
        self.assertFalse(report['corner_pass'])
        self.assertEqual(report['variation'], {'requested': 3, 'passed': 2, 'failed_runs': 1})
        partial = lab.evaluate(self.bound, lab.variation(1, 2), [], simulate)
        self.assertIsNone(partial['worst_margins'])
        with self.assertRaises(ValueError):
            lab.evaluate(self.bound, lab.LOADS, lab.LOADS, simulate)

    def test_pareto_and_local_probes(self):
        def simulate(bound, case):
            return dict(self.point, power_uw=200 + float(bound['Itail.DC'])), {}

        slopes = lab.sensitivity(self.controls, self.proposal, simulate)
        self.assertEqual(slopes['tail_current']['power_uw'], 2)
        self.assertEqual(slopes['input_width']['power_uw'], 0)
        row = lab.evaluate(self.bound, lab.LOADS, [], simulate)
        options = {'a': row, 'b': dict(row, worst_power_uw=230, area_proxy_um2=170),
                   'c': dict(row, worst_power_uw=260), 'd': dict(row, corner_pass=False),
                   'e': dict(row, failed=['draw_0'], worst_power_uw=100)}
        self.assertEqual(lab.pareto(options), ['a', 'b'])
