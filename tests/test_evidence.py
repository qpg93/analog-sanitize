"""Bound exports must survive rescoring, but never cross design points."""

import json
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from tests.test_package import ROOT, SKILL
from tests.test_policy import jsonschema
from tools import export_ota
from tools import replay_ota as ota

api = ota.measurements


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.spec = api.load_contract(ota.OTA / 'source/limits.json')
        self.payload, self.record = export_ota.recorded('round_2')

    def sign_for_test(self, payload, record):
        metadata = dict(record)
        metadata.pop('binding')
        return dict(metadata, binding=api.evidence_binding(self.spec, metadata, payload))

    def test_two_infeasible_results_cannot_make_a_feasible_point(self):
        first, earlier = export_ota.recorded('round_1')
        self.spec['metrics']['crossover_hz']['limit'] = Decimal(21000000)
        for payload, record in [(first, earlier), (self.payload, self.record)]:
            self.assertEqual(api.summarize_bound(self.spec, payload, record)['status'], 'violations')
        rows = self.payload.splitlines(keepends=True)
        rows[2] = first.splitlines(keepends=True)[2]
        mixed = b''.join(rows)
        with self.assertRaisesRegex(ValueError, 'stale'):
            api.summarize_bound(self.spec, mixed, self.record)
        # Even a new digest over a mixed export must fail the independent row identity checks.
        with self.assertRaisesRegex(ValueError, 'mixed'):
            api.summarize_bound(self.spec, mixed, self.sign_for_test(mixed, self.record))

    def test_precision_and_rescoring(self):
        phase = self.spec['metrics']['phase_margin_deg']
        for limit, outcome in [('55.58527', 'within_limits'), ('55.58532', 'inconclusive'),
                               ('55.58537', 'inconclusive'), ('55.58538', 'violations')]:
            phase['limit'] = Decimal(limit)
            self.assertEqual(api.summarize_bound(self.spec, self.payload, self.record)['status'], outcome)
        phase['definition'] = 'Different crossing'
        with self.assertRaises(ValueError):
            api.summarize_bound(self.spec, self.payload, self.record)

    def test_stale_data_and_unsupported_metadata(self):
        for key in api.IDS:
            changed = dict(self.record, **{key: 'other'})
            with self.assertRaises(ValueError):
                api.summarize_bound(self.spec, self.payload, changed)
        for delta in [dict(format='evidence-2'), dict(absolute_error={}), dict(simulations={}),
                      dict(unknown=True), dict(design_id=''), dict(simulations={'nominal': 'other'})]:
            record = self.sign_for_test(self.payload, dict(self.record, **delta))
            with self.assertRaises(ValueError):
                api.summarize_bound(self.spec, self.payload, record)
        for raw in ('-0.01', 'NaN', 'inf', '1u', 1, None):
            errors = dict(self.record['absolute_error'], gain_db=raw)
            record = self.sign_for_test(self.payload, dict(self.record, absolute_error=errors))
            with self.assertRaises(ValueError):
                api.summarize_bound(self.spec, self.payload, record)
        with self.assertRaises(ValueError):
            api.summarize_bound(self.spec, self.payload.replace(b'55.58532', b'56.58532'), self.record)
        with patch.object(ota, 'evidence_id', return_value='stale'):
            with self.assertRaises(ValueError):
                export_ota.recorded('round_2')

    def test_multiple_conditions_require_distinct_runs_and_complete_coverage(self):
        self.spec['conditions'].append('hot')
        runs = self.record['simulations']
        runs['hot'] = runs['nominal']
        with self.assertRaises(ValueError):
            api.summarize_bound(self.spec, self.payload, self.sign_for_test(self.payload, self.record))
        runs['hot'] = 'hot-1'
        rows = self.payload.partition(b'\n')[2].replace(b'nominal', b'hot')
        hot = rows.replace(runs['nominal'].encode(), b'hot-1')
        for extra, expected in [(b'', 'incomplete'), (hot, 'within_limits'),
                                (hot.replace(b'ok,247.1808', b'failed,'), 'incomplete')]:
            payload = self.payload + extra
            result = api.summarize_bound(self.spec, payload, self.sign_for_test(payload, self.record))
            self.assertEqual(result['status'], expected)
            if expected == 'incomplete':
                self.assertNotIn('margins', result)
        mixed = self.payload + rows
        with self.assertRaises(ValueError):
            api.summarize_bound(self.spec, mixed, self.sign_for_test(mixed, self.record))

    @unittest.skipUnless(jsonschema, 'CI installs jsonschema')
    def test_public_schema(self):
        schema = json.loads((ROOT / 'schemas/measurement-evidence.schema.json').read_text())
        jsonschema.validate(self.record, schema)
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(dict(self.record, format='wrong'), schema)

    def test_cli_export_and_no_implicit_downgrade(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'point'
            export = [sys.executable, '-m', 'tools.export_ota', 'round_2', path]
            subprocess.run(export, cwd=ROOT, capture_output=True, check=True)
            self.assertEqual(subprocess.run(export, cwd=ROOT, capture_output=True).returncode, 2)
            command = [sys.executable, SKILL / 'scripts/check_measurements.py', ota.OTA / 'source/limits.json']
            bound = [path / 'readings.csv']
            old = [ota.OTA / 'source/round-2.csv']
            option = ['--evidence', path / 'evidence.json']
            for args, code in [(bound + option, 0), (old + option, 2), (bound, 2)]:
                p = subprocess.run(command + args, cwd=tmp, capture_output=True, text=True)
                self.assertEqual(p.returncode, code)
                self.assertNotIn(self.record['proposal_id'], p.stdout + p.stderr)
                if not code:
                    self.assertEqual(json.loads(p.stdout)['evidence'], 'bound')
