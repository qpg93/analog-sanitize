import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.test_package import SKILL
from tools import replay_ota

SCRIPT = SKILL / 'scripts/check_measurements.py'
SOURCE = replay_ota.OTA / 'source'


class MeasurementTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.contract = json.loads((SOURCE / 'limits.json').read_text(encoding='utf-8'))
        self.rows = (SOURCE / 'round-2.csv').read_text(encoding='utf-8').splitlines()

    def run_check(self, lines, exit_code=0):
        (self.root / 'spec.json').write_text(json.dumps(self.contract), encoding='utf-8')
        (self.root / 'data.csv').write_text('\n'.join(lines), encoding='utf-8')
        result = subprocess.run([sys.executable, '-B', str(SCRIPT), 'spec.json', 'data.csv'],
                                capture_output=True, text=True, cwd=self.root, check=False)
        self.assertEqual(result.returncode, exit_code, result.stderr)
        self.assertNotIn('nominal', result.stdout + result.stderr)
        if exit_code == 2:
            self.assertFalse(result.stdout)
            return None
        return json.loads(result.stdout)

    def test_fixture_matches_independent_replay(self):
        point = json.loads(replay_ota.load('source/characterization.json'))['round_2']
        self.assertEqual({r['metric']: float(r['value']) for r in csv.DictReader(self.rows)}, point)
        result = self.run_check(self.rows[:1] + self.rows[:0:-1])
        self.assertEqual(result['status'], 'within_limits')
        self.assertEqual(result['measured'], 4)
        expected = list(replay_ota.margins(point).values())
        self.assertEqual(len(result['margins']), len(expected))
        for actual, reference in zip(result['margins'], expected):
            self.assertAlmostEqual(float(actual), reference)

    def test_missing_failed_and_worst_case(self):
        self.contract['conditions'].append('hot')
        partial = self.run_check(self.rows, 1)
        self.assertEqual(partial['missing'], 4)
        self.assertNotIn('margins', partial)
        rows = self.rows + [row.replace('nominal', 'hot') for row in self.rows[1:]]
        failed = self.run_check(rows[:-1] + ['hot,power_uw,uW,failed,'], 1)
        self.assertEqual(failed['failed'], 1)
        self.assertNotIn('margins', failed)
        result = self.run_check(rows[:-1] + ['hot,power_uw,uW,ok,286'], 1)
        self.assertEqual(result['status'], 'violations')
        self.assertEqual(float(result['margins'][-1]), -10)

    def test_invalid_measurement_table(self):
        for last in ('nominal,power_uw,uW,ok,-247.18', 'nominal,power_uw,uW,ok,0',
                     'nominal,power_uw,W,ok,247.18', 'nominal,power_uw,uW,failed,0',
                     'nominal,power_uw,uW,ok,NaN', 'nominal,power_uw,uW,ok,3u',
                     'nominal,current,uA,ok,50', 'other,power_uw,uW,ok,123', 'bad row'):
            with self.subTest(last=last):
                self.run_check(self.rows[:-1] + [last], 2)
        self.run_check(self.rows + self.rows[1:], 2)
        self.run_check(['header'], 2)

    def test_reject_unversioned_and_unknown_contract(self):
        self.contract.pop('format')
        self.run_check(self.rows, 2)
        self.contract['format'] = 'measurements-2'
        self.run_check(self.rows, 2)

    def test_invalid_metric_contract(self):
        metric = self.contract['metrics']['gain_db']
        metric['margin'] = 'percent'
        self.run_check(self.rows, 2)
        metric['margin'] = 'difference'
        metric['limit'] = False
        self.run_check(self.rows, 2)

    def test_documented_incomplete_example(self):
        text = (SKILL / 'references/measurements.md').read_text(encoding='utf-8')
        self.contract = json.loads(text.split('```json\n')[1].partition('```')[0])
        lines = text.split('```csv\n')[1].partition('```')[0].splitlines()
        self.assertEqual(self.run_check(lines, 1)['status'], 'incomplete')
