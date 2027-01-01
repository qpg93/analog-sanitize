import importlib
import itertools
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

try:
    import jsonschema
except ImportError:
    jsonschema = None

from tests.test_package import ROOT, SKILL

policy_api = importlib.import_module('skills.analog-sanitize.scripts.validate_policy')
SCRIPT = SKILL / 'scripts/validate_policy.py'
EXAMPLE = ROOT / 'examples/sizing'


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.policy = json.loads((EXAMPLE / 'policy.json').read_text())

    def run_check(self, plan, report=None, context=None, candidate=None):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'policy.json'
            path.write_text(plan if isinstance(plan, str) else json.dumps(plan))
            command = [sys.executable, '-O', str(SCRIPT), str(path)]
            if report is not None:
                review = Path(tmp) / 'review.json'
                ledger = json.loads((EXAMPLE / 'context.json').read_text()) if context is None else context
                text = (EXAMPLE / 'brief.md').read_bytes() if candidate is None else candidate
                if 'binding' not in report:
                    report = dict(report, format='review-1', binding=policy_api.fingerprint(plan, text, ledger))
                review.write_text(json.dumps(report))
                (path.parent / 'context').write_text(json.dumps(ledger))
                (path.parent / 'draft').write_bytes(text)
                command.extend(['--review', str(review), '--context', str(path.parent / 'context'),
                                '--candidate', str(path.parent / 'draft')])
            return subprocess.run(command, text=True, capture_output=True, check=False)

    def test_fail_closed_on_format_mismatch(self):
        old = json.loads((EXAMPLE / 'review.json').read_text())
        context = json.loads((EXAMPLE / 'context.json').read_text())
        for doc in (self.policy, old, context):
            with self.subTest(doc=doc['format']):
                version = doc.pop('format')
                self.assertEqual(self.run_check(self.policy, old, context).returncode, 2)
                doc['format'] = 'new-format'
                self.assertEqual(self.run_check(self.policy, old, context).returncode, 2)
                doc['format'] = version

    def test_review_is_specific_to_policy_draft_recipient_and_history(self):
        old = json.loads((EXAMPLE / 'review.json').read_text())
        context = json.loads((EXAMPLE / 'context.json').read_text())
        for change in [dict(plan=dict(self.policy, purpose='evaluation')),
                       dict(candidate=b'other'), dict(context=dict(context, recipient='B')),
                       dict(context=dict(context, prior={'gain': ['margin']}))]:
            args = dict(plan=self.policy, report=old)
            args.update(change)
            result = self.run_check(**args)
            self.assertEqual(result.returncode, 1)
            self.assertIn('stale_review', result.stdout)
        context.update(prior={'power': ['observation']}, protected={'power': ['target']})
        self.assertEqual(policy_api.history_problems(context), {'cumulative_disclosure'})
        context['prior'] = {'gain': ['observation']}
        self.assertFalse(policy_api.history_problems(context))

    def test_fact_registry_unifies_releases_and_rejects_ambiguity(self):
        context = json.loads((EXAMPLE / 'context.json').read_text())
        context.update(prior={'power': ['margin']}, protected={'p_dc': ['target']})
        for key in ('power', 'power ', 'POWER', 'P_DC', 'Ｐ_DC'):
            context['proposed'] = {key: ['observation']}
            self.assertEqual(policy_api.history_problems(context), {'cumulative_disclosure'})
        context['proposed'] = {'phase': ['observation']}
        self.assertFalse(policy_api.history_problems(context))
        for change in [dict(prior={'unknown': ['margin']}), dict(facts={'power': ['Power ']}),
                       dict(facts=dict(context['facts'], phase=[' P_DC'])), dict(facts=[]),
                       dict(facts={'power': ['p\u200b_dc']}), dict(proposed={'power': ['unknown']})]:
            with self.assertRaises(ValueError):
                policy_api.history_problems(dict(context, **change))
        del context['facts']
        context.update(format='history-1', proposed={'power': ['observation']}, protected={'power': ['target']})
        self.assertEqual(policy_api.history_problems(context), {'cumulative_disclosure'})

    def test_ceiling_and_explicit_veto(self):
        self.assertEqual(self.run_check(self.policy).returncode, 0)
        self.policy['level'] = 'L4'
        result = self.run_check(self.policy)
        self.assertEqual(result.returncode, 1)
        self.assertIn('level_exceeded', result.stdout)
        self.policy['level'] = 'L1'
        self.policy['exclude'].append('controls')
        result = self.run_check(self.policy)
        self.assertEqual(result.returncode, 1)
        self.assertIn('explicit_exclusion', result.stdout)

    def test_sizing_requires_semantics_even_without_requires(self):
        self.policy.pop('requires')
        del self.policy['fields']['controls']
        self.assertEqual(self.run_check(self.policy).returncode, 1)

    def test_invalid_plan_rejected_without_echo(self):
        for bad in ['{"fields":{},"fields":{}}', '[]', dict(self.policy, Secret='value'),
                    dict(self.policy, fields={'function': 'Secret'}), dict(self.policy, level='L5')]:
            result = self.run_check(bad)
            self.assertEqual(result.returncode, 2)
            self.assertNotIn('Secret', result.stdout + result.stderr)

    def test_decision_table_and_inconsistent_findings(self):
        for privacy, utility in itertools.product(('pass', 'incomplete', 'fail'), repeat=2):
            with self.subTest(privacy=privacy, utility=utility):
                record = {axis: {'status': s, 'findings': [] if s == 'pass' else ['unresolved']}
                          for axis, s in [('privacy', privacy), ('utility', utility)]}
                good = privacy == utility == 'pass'
                status = 'blocked' if privacy == 'fail' else 'needs_revision'
                record['release_status'] = 'human_review' if good else status
                self.assertEqual(self.run_check(self.policy, record).returncode, 0 if good else 1)
                record['release_status'] = 'approved' if good else 'human_review'
                self.assertEqual(self.run_check(self.policy, record).returncode, 2)
        record = json.loads((EXAMPLE / 'review.json').read_text())
        record['privacy']['findings'] = ['leaked']
        self.assertEqual(self.run_check(self.policy, record).returncode, 2)

    def test_published_example_and_documented_records(self):
        guide = (SKILL / 'references/disclosure.md').read_text(encoding='utf-8')
        examples = [json.loads(part.partition('```')[0]) for part in guide.split('```json')[1:]]
        self.assertEqual(len(examples), 2)
        self.assertEqual(self.run_check(*examples).returncode, 1)
        self.assertEqual(self.run_check(self.policy, json.loads((EXAMPLE / 'review.json').read_text())).returncode, 0)

    @unittest.skipUnless(jsonschema, 'CI installs jsonschema for schema checks')
    def test_contract_examples(self):
        for name, file in [('disclosure-policy', 'policy.json'), ('review-report', 'review.json'),
                           ('disclosure-history-2', 'context.json'), ('measurements', '../two-stage-ota/source/limits.json')]:
            schema = json.loads((ROOT / 'schemas' / (name + '.schema.json')).read_text())
            data = json.loads((EXAMPLE / file).read_text())
            self.assertEqual(schema['$id'], 'urn:analog-sanitize:' + data['format'])
            jsonschema.validate(data, schema)
            with self.assertRaises(jsonschema.ValidationError):
                jsonschema.validate(dict(data, format='unknown'), schema)
