"""Check comparison coverage and error semantics without running a simulator."""

import copy
import unittest
from unittest.mock import patch

from tools import compare_behavior as lab


class BehaviorTests(unittest.TestCase):
    def setUp(self):
        self.traces = {'dc': [[.88 + i*.01, .9] for i in range(5)],
                       'ac': [[10**(i/10), 0., -90.] for i in range(81)],
                       'step': [[i*.5e-9, .9] for i in range(201)]}

    def test_peak_error_and_missing_response(self):
        self.assertTrue(lab.compare(self.traces, self.traces, .9)['passed'])
        changed = copy.deepcopy(self.traces)
        changed['step'][90][1] += .001
        row = lab.compare(self.traces, changed, .9)
        self.assertFalse(row['passed'])
        self.assertAlmostEqual(row['peak_absolute_errors']['step_mv'], 1)
        for name in self.traces:
            for replacement in ([], [[float('nan')]*2] + self.traces[name][1:]):
                with self.assertRaises(ValueError):
                    lab.compare(self.traces, dict(self.traces, **{name: replacement}), .9)
        with self.assertRaises(ValueError):
            lab.compare(self.traces, self.traces, .905)

    def test_backends_use_the_same_external_load(self):
        for kind in ('reference', 'spice', 'va'):
            bench = lab.bench(kind, 1.6, .895, -5)
            self.assertEqual(bench.count('Cload y 0 1.6p'), 1)
            self.assertIn('dc Vin 0.875 0.915', bench)
        for name in ('port.sp', 'port.va'):
            self.assertNotIn('cload', (lab.MODELS / name).read_text().lower())
        with patch.object(lab.subprocess, 'run', side_effect=FileNotFoundError):
            with self.assertRaises(FileNotFoundError):
                lab.evaluate(['va'])
