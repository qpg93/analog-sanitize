"""Test a clean Git snapshot and build only the portable Skill. No tags or publication."""

import argparse
import hashlib
import importlib.util
import io
import os
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = 'analog-sanitize'
FILES = {
    'SKILL.md', 'agents/openai.yaml', 'scripts/check_measurements.py', 'scripts/check_terms.py',
    'scripts/validate_policy.py', 'references/analysis-behavioral.md', 'references/circuit-semantics.md',
    'references/disclosure.md', 'references/layout.md', 'references/measurements.md',
    'references/privacy-review.md', 'references/sizing.md', 'references/utility-review.md',
}


def snapshot(root, staged):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=ROOT)

    tree = (git('write-tree') if staged else git('rev-parse', 'HEAD^{tree}')).decode().strip()
    with tarfile.open(fileobj=io.BytesIO(git('archive', '--format=tar', tree))) as archive:
        for entry in archive:
            path = root / entry.name
            if not path.resolve().is_relative_to(root) or not (entry.isfile() or entry.isdir()):
                raise ValueError('unexpected archive member')
            if entry.isfile():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(archive.extractfile(entry).read())
    return tree


def package(root):
    skill = root / 'skills' / SKILL
    files = {p.relative_to(skill).as_posix() for p in skill.rglob('*') if not p.is_dir()}
    if files != FILES or any(p.is_symlink() for p in skill.rglob('*')):
        raise ValueError('review missing or unexpected Skill files before packaging')
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w') as archive:
        for name in sorted(files | {'LICENSE'}):
            path = root / name if name == 'LICENSE' else skill / name
            info = zipfile.ZipInfo(f'{SKILL}/{name}', date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())
    return buffer.getvalue()


def check(staged):
    if not all(importlib.util.find_spec(name) for name in ('yaml', 'jsonschema')):
        raise ValueError('install PyYAML and jsonschema in the development environment')
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        tree = snapshot(root, staged)
        payload = package(root)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONPATH='')
        subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-v'], cwd=root, env=env, check=True)
        subprocess.run([sys.executable, 'tools/replay_ota.py'], cwd=root, env=env,
                       stdout=subprocess.DEVNULL, check=True)
        if payload != package(root):
            raise ValueError('package changed during checks')
        print(f'Git tree: {tree}\nSkill ZIP SHA-256: {hashlib.sha256(payload).hexdigest()}')
        return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--staged', action='store_true', help='check the index instead of committed HEAD')
    parser.add_argument('--output', type=Path, help='optional new ZIP outside the repository')
    args = parser.parse_args()
    if args.output and (args.output.exists() or args.output.resolve().is_relative_to(ROOT)):
        parser.error('use a new output path outside this checkout')
    try:
        payload = check(args.staged)
        if args.output:
            with args.output.open('xb') as stream:
                stream.write(payload)
    except (OSError, ValueError, subprocess.SubprocessError, tarfile.TarError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
