"""Keep the skill copyable and the worked examples discoverable."""

from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

try:
    import yaml
except ImportError:
    yaml = None

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills' / 'analog-sanitize'


class PackageTests(unittest.TestCase):
    def check_links(self, root, docs):
        for doc in docs:
            text = doc.read_text(encoding='utf-8')
            for link in re.findall(r'\]\(([^)]+)\)', text):
                if link.startswith(('https://', '#')):
                    continue
                target = (doc.parent / link.partition('#')[0]).resolve()
                self.assertTrue(target.is_relative_to(root) and target.exists(), (doc, link))

    def test_standalone_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp).resolve() / SKILL.name
            shutil.copytree(SKILL, copy)
            self.check_links(copy, copy.rglob('*.md'))
            body = (copy / 'SKILL.md').read_text(encoding='utf-8')
            for ref in (copy / 'references').glob('*.md'):
                self.assertIn(f'(references/{ref.name})', body)
            for script in (copy / 'scripts').glob('*.py'):
                subprocess.run([sys.executable, '-B', str(script), '--help'],
                               cwd=tmp, capture_output=True, check=True)

    @unittest.skipUnless(yaml, 'CI installs PyYAML for metadata validation')
    def test_skill_metadata(self):
        front = (SKILL / 'SKILL.md').read_text(encoding='utf-8').split('---', 2)[1]
        metadata = yaml.safe_load(front)
        self.assertEqual(metadata['name'], SKILL.name)
        self.assertTrue(1 <= len(metadata['description']) <= 1024)
        agent = yaml.safe_load((SKILL / 'agents/openai.yaml').read_text(encoding='utf-8'))
        self.assertIn('$' + SKILL.name, agent['interface']['default_prompt'])

    def test_document_links_and_examples(self):
        self.check_links(ROOT, ROOT.glob('*.md'))
        for folder in ('docs', 'examples', 'calibration'):
            self.check_links(ROOT, (ROOT / folder).rglob('*.md'))
        for task in ('analysis', 'behavioral', 'layout', 'sizing'):
            self.assertTrue((ROOT / 'examples' / task / 'brief.md').is_file(), task)
