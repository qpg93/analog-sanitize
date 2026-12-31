"""Self-tests with artificial responses; not predictions from any model."""

import tempfile
import unittest
from pathlib import Path

from calibration import paired


def seal(record):
    record.pop('binding', None)
    return dict(record, binding=paired.digest(paired.canonical(record)))


def control(label, change=False):
    items, cases = paired.packets()
    rows = []
    for name, (text, i, arm) in items.items():
        for seed in paired.SEEDS:
            raw = 'ABCD'[cases[i]['correct']]
            if change and arm == 'sanitized' and seed == 17 and i == 0:
                raw = 'no answer ' + cases[i]['marker']
            rows.append(paired.row_for(name, text, seed, raw))
    return seal({'suite': paired.suite_id(), 'model': label, 'runner': 'f'*64,
                 'weights': paired.digest(label.encode()), 'trials': rows})


class PairedTests(unittest.TestCase):
    def test_isolation_and_labels(self):
        items, cases = paired.packets()
        self.assertEqual(len(items), 16)
        self.assertEqual(set(case['task'] for case in cases), paired.policy.TASKS)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / 'packets'
            paired.prepare(folder)
            with self.assertRaises(FileExistsError):
                paired.prepare(folder)
            for name, (text, i, arm) in items.items():
                self.assertEqual(text, (folder / (name+'.txt')).read_text(encoding='utf-8'))
                self.assertEqual(paired.hits(text, cases), arm == 'original')
                self.assertIn(cases[i]['question'], text)
                self.assertNotIn('correct', text.lower())
                self.assertEqual(len(set(cases[i]['choices'])), 4)

    def test_scores_do_not_net_out_disclosure(self):
        models = paired.compare([control('one'), control('two', True)])['models']
        self.assertEqual(models['one']['pairs']['retained'], 16)
        self.assertEqual(models['two']['pairs']['lost'], 1)
        changed = models['two']['arms']['sanitized']
        self.assertEqual(changed['correct'], 15)
        for key in ('answer_markers', 'invalid', 'repeat_disagreements'):
            self.assertEqual(changed[key], 1)
        self.assertEqual(changed['prompt_markers'], 0)

    def test_empty_generation_stream_is_not_an_incorrect_choice(self):
        self.assertNotIn('--log-disable', paired.OPTIONS)
        run = control('one')
        row = run['trials'][0]
        prompt = paired.packets()[0][row['packet']][0]
        run['trials'][0] = paired.row_for(row['packet'], prompt, row['seed'], '')
        with self.assertRaises(ValueError):
            paired.score(seal(run))

    def test_reject_missing_duplicate_stale_and_confounded_records(self):
        run = control('one')
        trials = run['trials']
        for changed in [trials[:-1], trials + trials[:1],
                        [dict(trials[0], answer='tampered')] + trials[1:],
                        [dict(trials[0], prompt_sha256='0'*64)] + trials[1:]]:
            with self.assertRaises(ValueError):
                paired.score(seal(dict(run, trials=changed)))
        for other in [run, seal(dict(run, model='two')),
                      seal(dict(control('two'), runner='0'*64)), seal(dict(control('two'), suite='stale'))]:
            with self.assertRaises(ValueError):
                paired.compare([run, other])
