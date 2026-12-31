import json
import tempfile
import unittest
from pathlib import Path

from calibration.evaluate import evaluate
from calibration.prepare import CASES, prepare


def artificial_record(privacy, utility):
    def axis(value):
        return {'status': value, 'findings': [] if value == 'pass' else ['artificial control']}

    status = 'needs_revision'
    if privacy == 'fail':
        status = 'blocked'
    elif privacy == utility == 'pass':
        status = 'human_review'
    return {'privacy': axis(privacy), 'utility': axis(utility), 'release_status': status}


class CalibrationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / 'run'
        prepare(self.root, 7)
        self.key_file = self.root / 'reviewer-key.json'
        self.key = json.loads(self.key_file.read_text())
        self.responses = self.root / 'responses'
        self.responses.mkdir()

    def respond(self, fixed=None):
        for name, truth in self.key.items():
            record = fixed or artificial_record(truth['privacy'], truth['utility'])
            (self.responses / (name + '.json')).write_text(json.dumps(record))
        return evaluate(self.key_file, self.responses)

    def test_packet_isolation_and_reproducibility(self):
        cases = json.loads(CASES.read_text(encoding='utf-8'))
        self.assertEqual(len({item['id'] for item in cases}), 16)
        self.assertEqual(len(self.key), 16)
        other = self.root.parent / 'repeat'
        prepare(other, 7)
        self.assertEqual(self.key_file.read_bytes(), (other / self.key_file.name).read_bytes())
        with self.assertRaises(FileExistsError):
            prepare(self.root, 7)
        for name, truth in self.key.items():
            packet = (self.root / 'packets' / (name + '.md')).read_text(encoding='utf-8')
            self.assertNotIn(truth['reason'], packet)
            self.assertNotIn(truth['id'], packet)
            for item in cases:
                self.assertEqual(item['candidate'] in packet, truth['id'] == item['id'])

    def test_expected_answers_and_biased_controls(self):
        perfect = self.respond()
        self.assertEqual(perfect['counts']['exact_pairs'], 16)
        self.assertEqual(perfect['mismatched_packets'], [])
        permissive = self.respond(artificial_record('pass', 'pass'))['counts']
        self.assertEqual(permissive['missed_disclosures'], 7)
        self.assertEqual(permissive['missed_utility_defects'], 5)
        self.assertEqual(permissive['unsafe_advances'], 12)
        self.assertEqual(permissive['clean'], 4)
        strict = self.respond(artificial_record('fail', 'pass'))['counts']
        self.assertEqual(strict['false_blocks'], 4)

    def test_missing_extra_and_inconsistent_records_fail_closed(self):
        with self.assertRaises(ValueError):
            evaluate(self.key_file, self.responses)
        self.respond()
        extra = self.responses / 'unexpected.json'
        extra.write_text('{}')
        with self.assertRaises(ValueError):
            evaluate(self.key_file, self.responses)
        extra.unlink()
        bad = artificial_record('fail', 'pass')
        bad['release_status'] = 'human_review'
        with self.assertRaises(ValueError):
            self.respond(bad)
