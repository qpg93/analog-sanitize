import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / 'skills' / 'analog-sanitize' / 'scripts' / 'check_terms.py'


class CheckTermsTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.terms = Path(temp.name) / 'private.terms'
        self.draft = Path(temp.name) / 'draft.md'

    def check(self, candidate):
        return subprocess.run(
            [sys.executable, str(CHECKER), '--terms', str(self.terms), str(candidate)],
            text=True, capture_output=True, check=False,
        )

    def test_only_report_line_numbers(self):
        self.terms.write_text('\ufeffSecret_Cell\nSC45\n', encoding='utf-8')
        self.draft.write_text('header\nxSECRET_cell SC45\nＳＣ４５\n', encoding='utf-8')
        result = self.check(self.draft)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, 'Known term on line 2.\nKnown term on line 3.\n')
        self.assertEqual(result.stderr, '')

    def test_sizing_example_keeps_local_aliases_out_of_brief(self):
        example = ROOT / 'examples' / 'sizing'
        self.terms.write_text('AmberQuay\nAZ_FRONT_72\nMN31\nMN32\nITAIL_7\nCSTAB_9\n', encoding='utf-8')
        self.assertEqual(self.check(example / 'input.md').returncode, 1)
        result = self.check(example / 'brief.md')
        self.assertEqual(result.returncode, 0)
        self.assertIn('Manual disclosure review', result.stdout)

    def test_reject_empty_or_non_text_input(self):
        for terms, draft in [(b' \n', b'text'), (b'term', b''), (b'term', b'\0text'), (b'\xff', b'text')]:
            with self.subTest(terms=terms, draft=draft):
                self.terms.write_bytes(terms)
                self.draft.write_bytes(draft)
                self.assertEqual(self.check(self.draft).returncode, 2)

    def test_missing_input_does_not_echo_private_path(self):
        result = self.check(self.draft)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(str(self.terms), result.stderr)


if __name__ == '__main__':
    unittest.main()
