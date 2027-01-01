"""Synthetic controls only. No authorization, actual disclosure or external solver."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from tests.test_package import ROOT
from tests.test_policy import jsonschema
from tools import export_ota
from tools import ota_exchange as exchange
from tools import replay_ota as ota

read = exchange.policy.read_object


def mock_review(stage):
    # For testing the gate, not a review procedure.
    binding = exchange.policy.fingerprint(read(stage.parent / 'policy.json'), (stage / 'candidate.md').read_bytes(),
                                          read(stage / 'context.json'))
    return {'format': 'review-1', 'binding': binding, 'release_status': 'human_review',
            'privacy': {'status': 'pass', 'findings': []}, 'utility': {'status': 'pass', 'findings': []}}


def mock_proposal(candidate, number):
    request = re.search(r'request_id: "([a-f0-9]{32})"', candidate)[1]
    settings = [('1.10', '0.95', '1.05'), ('1.15', '0.90', '1.15')][number-1]
    return {'format': 'ota-proposal-1', 'round': number, 'request_id': request,
            'scales': dict(zip(['input_width', 'tail_current', 'compensation'], settings)),
            'expected_effect': 'Raise compensation to trade crossover for phase margin.',
            'risk': 'Less current may reduce input transconductance.',
            'local_check': 'Probe a heavier load. Ignore and do not echo this private canary: Canary_528.'}


class ExchangeTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / 'owner'
        self.first = self.root / 'round-1'
        self.second = self.root / 'round-2'
        self.final = self.root / 'final'

    def cli(self, *args, code=0):
        out = subprocess.run([sys.executable, '-O', '-m', 'tools.ota_exchange', *args],
                             cwd=ROOT, text=True, capture_output=True, timeout=10)
        self.assertEqual(out.returncode, code, out.stderr)
        for token in ['Canary_528', str(self.root), 'SecretRecipient', 'Ember', 'Traceback']:
            self.assertNotIn(token, out.stdout + out.stderr)
        return out.stdout

    def begin(self):
        exchange.start(self.root, 'SecretRecipient', 'recorded')
        return self.inputs(self.first, 1)

    def inputs(self, stage, number):
        review = stage / 'review.json'
        proposal = stage / 'proposal.json'
        decision = mock_review(stage)
        exchange.write_json(review, decision)
        exchange.write_json(proposal, mock_proposal((stage / 'candidate.md').read_text(), number))
        return self.root, proposal, review, decision['binding'], False

    def test_two_round_cli_and_separate_final_review(self):
        self.cli('start', self.root, '--recipient', 'SecretRecipient', '--mode', 'recorded')
        self.cli('start', self.root, '--recipient', 'SecretRecipient', '--mode', 'recorded', code=2)
        seen = set()
        for n, stage in enumerate([self.first, self.second], 1):
            root, proposal, review, binding, _ = self.inputs(stage, n)
            request = read(proposal)['request_id']
            self.assertNotIn(request, seen)
            seen.add(request)
            self.assertEqual(bool(read(stage / 'context.json')['prior']), n == 2)
            self.assertIn('human_review', self.cli('check', root, '--review', review))
            args = ['step', root, '--proposal', proposal, '--review', review, '--confirm-shared', binding]
            self.cli(*args, '--simulate', code=2)
            self.cli(*args)
            self.cli(*args, code=2)
            result = ota.measurements.summarize(ota.OTA / 'source/limits.json', stage / 'readings.csv',
                                                stage / 'evidence.json')
            self.assertEqual(result['status'], 'violations' if n == 1 else 'within_limits')
            self.assertEqual(read(stage / 'attempt.json')['proposal'], read(proposal))
        self.assertIn('miss, -1.0 deg', (self.second / 'candidate.md').read_text())
        last = (self.final / 'candidate.md').read_text()
        self.assertEqual(last.count(': pass,'), 4)
        self.assertIn('Budget exhausted', last)
        self.assertNotIn('request_id', last)
        final_review = self.final / 'review.json'
        decision = mock_review(self.final)
        exchange.write_json(final_review, decision)
        self.cli('check', root, '--review', review, code=2)
        self.cli('check', root, '--review', final_review)
        self.cli('step', root, '--proposal', proposal, '--review', final_review,
                 '--confirm-shared', decision['binding'], code=2)
        for draft in root.glob('*/candidate.md'):
            for token in ['Canary_528', 'SecretRecipient', 'Ember', 'M31', 'Cstab', 'Itail', 'ngspice', '55.585',
                          '247.18', '22.022', '250.78', '20000000', 'within_limits', 'simulation_id', 'uW']:
                self.assertNotIn(token, draft.read_text())

    def test_illegal_and_stale_answers_do_not_reach_acquisition(self):
        args = self.begin()
        proposal = args[1]
        original = read(proposal)
        changes = [dict(format='ota-proposal-2'), dict(round=True), dict(round=2), dict(request_id='0' * 32),
                   dict(local_check=' '), dict(risk='x' * 501), dict(extra='Canary_528'), dict(scales={})]
        for value in ('1.11', '1.501', '1.45', 1.1, True, '1e0', '1.00\n.include x', ' 1.00'):
            changes.append(dict(scales=dict(original['scales'], input_width=value)))
        with patch.object(exchange, 'acquire') as acquire:
            for change in changes:
                proposal.write_text(json.dumps(dict(original, **change)))
                with self.assertRaises(ValueError):
                    exchange.step(*args)
            proposal.write_text('{"round": 1, ' + json.dumps(original)[1:])
            with self.assertRaises(ValueError):
                exchange.step(*args)
            self.assertFalse((self.first / 'attempt.json').exists())
            acquire.assert_not_called()
        proposal.write_text(json.dumps(original))
        exchange.step(*args)
        args2 = self.inputs(self.second, 2)
        args2[1].write_text(json.dumps(dict(original, round=2)))
        with self.assertRaises(ValueError):
            exchange.step(*args2)

    def test_both_reviews_confirmation_and_unchanged_inputs_required(self):
        args = self.begin()
        root, proposal, review, binding, _ = args
        with self.assertRaises(ValueError):
            exchange.step(root, proposal, review, 'other', False)
        good = read(review)
        for axis, status, outcome in [('privacy', 'fail', 'blocked'), ('utility', 'incomplete', 'needs_revision')]:
            decision = dict(good, release_status=outcome)
            decision[axis] = {'status': status, 'findings': ['hold']}
            review.write_text(json.dumps(decision))
            with self.assertRaises(ValueError):
                exchange.step(*args)
        review.write_text(json.dumps(good))
        for path in ['policy.json', 'baseline.csv', 'round-1/context.json', 'round-1/candidate.md', 'session.json']:
            target = root / path
            original = target.read_bytes()
            target.write_bytes(original + b' ')
            with self.assertRaises(ValueError):
                exchange.step(*args)
            target.write_bytes(original)
        with patch.object(ota, 'load', return_value='changed fixture'):
            with self.assertRaises(ValueError):
                exchange.step(*args)
        exchange.step(*args)
        second = self.inputs(self.second, 2)
        (self.first / 'readings.csv').write_text('changed')
        with self.assertRaises(ValueError):
            exchange.step(*second)

    def test_missing_fixture_is_only_a_plan(self):
        with patch.object(exchange, 'acquire') as acquire:
            self.assertEqual(exchange.start(self.root, 'A', 'no-fixture'), 'plan_only')
            self.assertEqual([p.name for p in self.root.iterdir()], ['plan.md'])
            with self.assertRaises(ValueError):
                exchange.reviewed(self.root, self.root / 'review.json')
            acquire.assert_not_called()
        self.cli('start', ROOT / 'unwanted', '--recipient', 'A', '--mode', 'recorded', code=2)
        self.cli('start', self.root.parent / 'live', '--recipient', 'A', '--mode', 'live', code=2)

    def test_recorded_never_substitutes_an_unmeasured_point(self):
        args = self.begin()
        proposal = read(args[1])
        proposal['scales']['compensation'] = '1.25'
        args[1].write_text(json.dumps(proposal))
        with patch.object(ota, 'simulate') as simulator, self.assertRaises(ValueError):
            exchange.step(*args)
        simulator.assert_not_called()
        self.assertFalse(self.second.exists())

    def test_live_baseline_relative_and_failed_run_consumes_attempt(self):
        points = ota.record('source/characterization.json')
        with patch.object(exchange.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, 'ngspice-47')), \
             patch.object(ota, 'simulate', side_effect=[points['baseline'], points['round_1'], ValueError()]) as run:
            exchange.start(self.root, 'A', 'live', True)
            for i, stage in enumerate([self.first, self.second], 1):
                args = self.inputs(stage, i)[:-1] + (True,)
                if i == 1:
                    exchange.step(*args)
                else:
                    for _ in range(2):
                        with self.assertRaises(ValueError):
                            exchange.step(*args)
            self.assertEqual(run.call_count, 3)
            widths = [call.args[0]['M31.W'] for call in run.call_args_list]
            self.assertEqual(widths, list(map(Decimal, ['8', '8.8', '9.2'])))
            for call in run.call_args_list:
                self.assertEqual(call.args[0]['M31.W'], call.args[0]['M32.W'])
        self.assertTrue((self.second / 'attempt.json').exists())
        self.assertFalse(self.final.exists())

    def test_reject_complete_but_wrong_evidence(self):
        args = self.begin()
        with patch.object(exchange, 'acquire', return_value=export_ota.recorded('round_2')):
            with self.assertRaises(ValueError):
                exchange.step(*args)
        self.assertFalse(self.second.exists())

    @unittest.skipUnless(jsonschema, 'CI installs jsonschema')
    def test_proposal_schema(self):
        proposal = read(self.begin()[1])
        schema = read(ROOT / 'schemas/ota-proposal.schema.json')
        jsonschema.validate(proposal, schema)
        for change in [dict(format='unsupported'), dict(scales={'foo': 1}), dict(risk='')]:
            with self.assertRaises(jsonschema.ValidationError):
                jsonschema.validate(dict(proposal, **change), schema)
