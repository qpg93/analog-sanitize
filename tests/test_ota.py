import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.test_package import ROOT
from tests.test_policy import jsonschema
from tools import replay_ota as ota


class OtaTests(unittest.TestCase):
    def setUp(self):
        self.controls = json.loads(ota.load('review/controls.json'))
        self.proposals = json.loads(ota.load('review/proposals.json'))

    def test_renamed_models_do_not_collide_with_nodes(self):
        for name in ('source/circuit.sp', 'levels/L1.sp'):
            deck = ota.load(name).casefold()
            models = set(re.findall(r'(?m)^\.model (\w+)', deck))
            devices = [line.split() for line in deck.splitlines() if line.startswith('m')]
            self.assertEqual(len(devices), 7)
            for device in devices:
                self.assertIn(device[5], models)
                self.assertTrue(models.isdisjoint(device[1:5]))

    def test_views_withhold_private_material(self):
        for name in ('L1.sp', 'L2.sp', 'L3.md', 'L4.md'):
            view = ota.load('levels/' + name).lower()
            self.assertNotRegex(view, r'sandlark|ember|toy_[np]|xt?front|m31|itail|cstab')
            if name != 'L1.sp':
                self.assertNotRegex(view, r'\.model|\b(?:8u|40u|1\.2p)\b')
            if name.endswith('.md'):
                self.assertNotRegex(view, r'\.subckt|(?m:^m\d+ )')
        self.assertNotRegex(ota.load('levels/L4.md').lower(), r'mirror|two.stage|tail current')

    @unittest.skipUnless(jsonschema, 'CI installs jsonschema')
    def test_binding_schema(self):
        schema = json.loads((ROOT / 'schemas/sizing-controls.schema.json').read_text())
        jsonschema.validate(self.controls, schema)

    def test_control_contract_and_duplicate_keys(self):
        for change in ({'role': ''}, {'step': 0}, {'unit': None}, {'max': 0.95}, {'targets': []},
                       {'unknown': 1}, {'min': True}, {'baseline': float('inf')}):
            modified = dict(self.controls, input_width=dict(self.controls['input_width'], **change))
            with self.assertRaises(ValueError):
                ota.bind(modified, self.proposals['baseline'])
        with patch.object(ota, 'load', return_value='{"x": 1, "x": 2}'):
            with self.assertRaises(ValueError):
                ota.record('review/proposals.json')

    def test_bad_settings_are_not_clipped(self):
        base = self.proposals['baseline']
        for proposal in [{}, dict(base, extra=1), dict(base, tail_current=True),
                         dict(base, input_width=1.41), dict(base, compensation=1.03)]:
            with self.assertRaises(ValueError):
                ota.bind(self.controls, proposal)
        self.controls['tail_current']['targets'] = ['M31.W']
        with self.assertRaises(ValueError):
            ota.bind(self.controls, base)

    def test_ngspice_binding_collisions_compare_the_entire_scoped_path(self):
        base = self.proposals['baseline']
        self.controls['tail_current']['targets'].append('m31.w')
        with self.assertRaisesRegex(ValueError, 'overlapping'):
            ota.bind(self.controls, base)
        self.controls['tail_current']['targets'].pop()
        self.controls['input_width']['targets'] = ['X1.M31.W', 'X2.m31.w']
        self.assertIn('X2.m31.w', ota.bind(self.controls, base))
        self.controls['input_width']['targets'].append('x1.m31.w')
        with self.assertRaisesRegex(ValueError, 'overlapping'):
            ota.bind(self.controls, base)

    def test_replay_from_baseline_without_running_a_deck(self):
        with patch.object(ota.subprocess, 'run', side_effect=AssertionError):
            start, first, second = ota.replay()
        self.assertEqual([row['nominal_pass'] for row in (start, first, second)], [False, False, True])
        self.assertAlmostEqual(start['margins']['crossover_pct'], 12.45575)
        self.assertLess(first['margins']['phase_deg'], 0)
        self.assertEqual(first['bindings']['M31.W'], 8.8)
        self.assertEqual(second['bindings'], {'M31.W': 9.2, 'M32.W': 9.2, 'Itail.DC': 36, 'Cstab.C': 1.38})
        self.assertLess(second['power_uw'], start['power_uw'])
        self.assertGreater(second['gate_area_um2'], start['gate_area_um2'])

    def test_missing_or_failed_corner_is_not_feasible(self):
        nominal = json.loads(ota.load('source/characterization.json'))['round_2']
        for failed in ({}, {'other': None}):
            self.assertIsNone(ota.worst_case(dict(failed, nominal=nominal), ['nominal', 'other']))
        cases = {'nominal': nominal, 'other': dict(nominal, phase_margin_deg=50)}
        self.assertEqual(ota.worst_case(cases, list(cases))['phase_deg'], -5)

    def test_evidence_cannot_follow_a_round_name(self):
        original = ota.load
        for path in ('review/proposals.json', 'source/testbench.sp', 'source/circuit.sp',
                     'review/controls.json', 'source/characterization.json'):
            def mutate(key):
                text = original(key)
                if key != path:
                    return text
                if path.endswith('.sp'):
                    return text + '* changed\n'
                data = json.loads(text)
                if 'proposals' in path:
                    data['round_2'] = data['baseline']
                elif 'controls' in path:
                    data['input_width']['baseline'] += 1
                else:
                    data['round_2']['power_uw'] += 1
                return json.dumps(data)
            with self.subTest(path=path), patch.object(ota, 'load', side_effect=mutate):
                with self.assertRaisesRegex(ValueError, 'stale'):
                    list(ota.replay())

    def test_rescore_with_tighter_phase_limit(self):
        spec = json.loads(ota.load('source/limits.json'))
        point = json.loads(ota.load('source/characterization.json'))['round_2']
        spec['metrics']['phase_margin_deg']['limit'] = 56
        with tempfile.TemporaryDirectory() as tmp, patch.object(ota, 'OTA', Path(tmp)):
            (ota.OTA / 'source').mkdir()
            (ota.OTA / 'source/limits.json').write_text(json.dumps(spec))
            self.assertAlmostEqual(ota.margins(point)['phase_deg'], -0.41468)

    def test_incomplete_or_failed_output_rejected(self):
        log = 'power_uw = 200\ngain = 70\ncrossover = 2e7\nphase_margin = 60\n'
        self.assertEqual(ota.parse_measurements(log)['crossover_hz'], 20e6)
        for bad in ['', log + log, log + 'Error: too few nodes', log.replace('200', 'nan')]:
            with self.assertRaises(ValueError):
                ota.parse_measurements(bad)
