"""No private extras or repository-only dependencies in the Skill ZIP."""

import io
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from tests.test_package import ROOT, SKILL
from tools import release_check as release


class ReleaseTests(unittest.TestCase):
    def test_only_reviewed_files_and_license(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / 'skills' / release.SKILL
            shutil.copytree(SKILL, skill, ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copyfile(ROOT / 'LICENSE', root / 'LICENSE')
            data = release.package(root)
            (skill / 'SKILL.md').touch()
            self.assertEqual(data, release.package(root))
            with zipfile.ZipFile(io.BytesIO(data)) as package:
                self.assertEqual(set(package.namelist()), {f'analog-sanitize/{name}'
                                                           for name in release.FILES | {'LICENSE'}})
                self.assertEqual(package.read('analog-sanitize/LICENSE'), (ROOT / 'LICENSE').read_bytes())
            (skill / 'unreviewed.txt').write_text('invented negative control')
            with self.assertRaises(ValueError):
                release.package(root)
            (skill / 'unreviewed.txt').unlink()
            (skill / 'SKILL.md').unlink()
            with self.assertRaises(ValueError):
                release.package(root)

    def test_no_write_inside_checkout_or_over_existing_file(self):
        for location in (ROOT / 'README.md', ROOT / 'not-a-package.zip'):
            p = subprocess.run([sys.executable, '-m', 'tools.release_check', '--output', location],
                               cwd=ROOT, capture_output=True, text=True, timeout=5)
            self.assertEqual(p.returncode, 2)
            self.assertIn('outside this checkout', p.stderr)
