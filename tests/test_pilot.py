"""Only synthetic attestations. These checks never imply deployment approval."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.test_package import ROOT
from tools import pilot


class PilotTests(unittest.TestCase):
    def setUp(self):
        sections = (ROOT / 'docs/PILOT.md').read_text(encoding='utf-8').split('```json\n')[1:]
        self.plan, self.ledger = [json.loads(s.partition('```')[0]) for s in sections]
        self.row = self.ledger['trials']['T1']

    def test_documented_case_and_gate_failures(self):
        self.assertEqual(pilot.summarize(self.plan, self.ledger)['status'], 'withhold')
        self.row.update(gates=dict.fromkeys(pilot.GATES, 'pass'), receipt='b'*64)
        self.assertEqual(pilot.summarize(self.plan, self.ledger)['status'], 'owner_review_only')
        for gate in pilot.GATES:
            for reason in ('fail', 'incomplete'):
                self.row['gates'][gate] = reason
                result = pilot.summarize(self.plan, self.ledger)
                self.assertEqual(result['status'], 'withhold')
                self.assertEqual(result['exceptions'][gate][reason], 1)
            self.row['gates'][gate] = 'pass'
        self.ledger['trials'].clear()
        self.assertEqual(pilot.summarize(self.plan, self.ledger)['missing'], 1)

    def test_provenance_and_role_conflicts(self):
        row = self.row
        for change in (dict(binding='c'*64), dict(task='layout'), dict(roles=dict(row['roles'], owner='r1')),
                       dict(gates=dict(row['gates'], owner_verification='pass')), dict(unknown='unsafe')):
            self.ledger['trials']['T1'] = dict(row, **change)
            with self.assertRaises(ValueError):
                pilot.summarize(self.plan, self.ledger)
        self.plan['trials']['T2'] = self.plan['trials']['T1']
        self.ledger['trials'] = dict.fromkeys(('T1', 'T2'), dict(row, receipt='d'*64))
        with self.assertRaises(ValueError):
            pilot.summarize(self.plan, self.ledger)

    def test_cli_suppresses_identifiers_and_paths(self):
        self.row['roles']['author'] = 'InvisibleReviewer'
        with tempfile.TemporaryDirectory() as tmp:
            plan, ledger = Path(tmp)/'plan', Path(tmp)/'ledger'
            plan.write_text(json.dumps(self.plan))
            for text, code in ((json.dumps(self.ledger), 1), ('{"trials":{},"trials":{}}', 2),
                               (json.dumps(self.ledger).replace('incomplete', 'pass').replace('null', '"'+'b'*64+'"'), 0)):
                ledger.write_text(text)
                p = subprocess.run([sys.executable, '-m', 'tools.pilot', plan, ledger], cwd=ROOT,
                                   capture_output=True, text=True)
                self.assertEqual(p.returncode, code)
                for value in ('InvisibleReviewer', tmp, 'T1', 'a'*64):
                    self.assertNotIn(value, p.stdout + p.stderr)
