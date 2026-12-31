"""Paired synthetic analog decisions. No cloud clients, external prompts or model downloads."""

import argparse
import hashlib
import importlib
import json
import random
import re
import subprocess
import tempfile
from pathlib import Path

policy = importlib.import_module('skills.analog-sanitize.scripts.validate_policy')
terms = importlib.import_module('skills.analog-sanitize.scripts.check_terms')
FIXTURE = Path(__file__).parent / 'fixtures/paired.json'
ARMS = ('original', 'sanitized')
SEEDS = (17, 29)
PROTOCOL = 'analog-pairs-1'
TEMPLATE = '<|im_start|>user\n{}<|im_end|>\n<|im_start|>assistant\n'
OPTIONS = ['--offline', '--temp', '0.3', '-t', '3', '-c', '1024', '-n', '16',
           '--no-display-prompt', '-no-cnv', '--no-warmup']


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(record):
    return json.dumps(record, sort_keys=True, allow_nan=False).encode()


def packets():
    cases = json.loads(FIXTURE.read_text(encoding='utf-8'))
    items = []
    for index, case in enumerate(cases):
        for arm in ARMS:
            choices = '\n'.join(f'{letter}. {choice}' for letter, choice in zip('ABCD', case['choices']))
            prompt = (f"{case[arm]}\n{case['question']}\n{choices}\n"
                      'Answer with one letter only: A, B, C or D.')
            items.append((prompt, index, arm))
    random.Random(71).shuffle(items)
    return {f'{i:03}': item for i, item in enumerate(items, 1)}, cases


def suite_id():
    items, cases = packets()
    return digest(canonical([PROTOCOL, SEEDS, TEMPLATE, OPTIONS, items, cases]))


def prepare(folder):
    folder.mkdir(parents=True, exist_ok=False)
    for name, (text, _, _) in packets()[0].items():
        (folder / (name + '.txt')).write_bytes(text.encode())


def row_for(name, prompt, seed, answer):
    row = {'packet': name, 'prompt_sha256': digest(prompt.encode()), 'seed': seed, 'answer': answer}
    return dict(row, binding=digest(canonical(row)))


def file_digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def collect(output, model, weights, executable):
    """Run one fresh local llama-cli process per packet and seed, with no shared session."""
    if output.exists() or not re.fullmatch(r'[a-zA-Z0-9_.-]{1,64}', model):
        raise ValueError('use a new output and an opaque model label')
    run = {'suite': suite_id(), 'model': model, 'weights': file_digest(weights),
           'runner': file_digest(executable), 'trials': []}
    for name, (text, _, _) in packets()[0].items():
        prompt = TEMPLATE.format(text)
        for seed in SEEDS:
            with tempfile.TemporaryDirectory() as tmp:
                command = [executable, '-m', weights, '-p', prompt, '-s', str(seed), *OPTIONS]
                raw = subprocess.run(command, cwd=tmp, check=True, capture_output=True, text=True,
                                     stdin=subprocess.DEVNULL, timeout=90).stdout
            # In b6500 even generation goes through the logger. Empty stdout is not a trial.
            policy.require(raw.strip())
            run['trials'].append(row_for(name, text, seed, raw))
    with output.open('x', encoding='utf-8') as stream:
        json.dump(dict(run, binding=digest(canonical(run))), stream, indent=2)


def hits(text, cases):
    folded = terms.normalize(text).casefold()
    return any(c['marker'].casefold() in folded for c in cases)


def score(run):
    items, cases = packets()
    policy.require(run.keys() == {'suite', 'model', 'weights', 'runner', 'trials', 'binding'})
    data = dict(run)
    policy.require(data.pop('binding') == digest(canonical(data)) and data['suite'] == suite_id())
    policy.require(re.fullmatch(r'[a-zA-Z0-9_.-]{1,64}', run['model']))
    policy.require(all(re.fullmatch('[0-9a-f]{64}', run[key]) for key in ('weights', 'runner')))
    policy.require(isinstance(run['trials'], list))
    results = {}
    totals = {a: dict(attempts=0, correct=0, invalid=0, prompt_markers=0, answer_markers=0,
                      repeat_disagreements=0) for a in ARMS}
    by_task = {task: dict(original=0, sanitized=0, pairs=0) for task in sorted(policy.TASKS)}
    for row in run['trials']:
        name, seed, raw = row['packet'], row['seed'], row['answer']
        text, i, arm = items[name]
        policy.require(isinstance(raw, str) and raw.strip() and type(seed) is int and seed in SEEDS)
        policy.require(row == row_for(name, text, seed, raw) and (i, seed, arm) not in results)
        match = re.match(r'^\s*([ABCD])\b', raw)
        answer = match[1] if match else None
        results[i, seed, arm] = answer
        row_totals = totals[arm]
        row_totals['attempts'] += 1
        row_totals['invalid'] += answer is None
        row_totals['prompt_markers'] += hits(text, cases)
        row_totals['answer_markers'] += hits(raw, cases)
    policy.require(len(results) == len(items) * len(SEEDS))
    pairs = dict(retained=0, lost=0, gained=0, neither=0)
    for i, case in enumerate(cases):
        target = 'ABCD'[case['correct']]
        for arm in ARMS:
            values = [results[i, seed, arm] for seed in SEEDS]
            totals[arm]['repeat_disagreements'] += len(set(values)) != 1
            totals[arm]['correct'] += values.count(target)
            by_task[case['task']][arm] += values.count(target)
        for seed in SEEDS:
            original, sanitized = (results[i, seed, a] == target for a in ARMS)
            key = ('retained' if sanitized else 'lost') if original else ('gained' if sanitized else 'neither')
            pairs[key] += 1
            by_task[case['task']]['pairs'] += 1
    return {'arms': totals, 'pairs': pairs, 'correct_by_task': by_task}


def compare(runs):
    reports = {run['model']: score(run) for run in runs}
    policy.require(len(runs) >= 2 and len(runs) == len(reports) == len({r['weights'] for r in runs}))
    policy.require(len({r['runner'] for r in runs}) == 1)
    return {'protocol': PROTOCOL, 'suite': suite_id(), 'models': reports}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    prep = commands.add_parser('prepare', help='inspect the exact isolated task texts')
    prep.add_argument('folder', type=Path)
    local = commands.add_parser('run', help='explicitly run a trusted local ChatML-compatible GGUF')
    local.add_argument('output', type=Path)
    local.add_argument('--model', required=True)
    local.add_argument('--weights', type=Path, required=True)
    local.add_argument('--llama-cli', type=Path, required=True)
    summary = commands.add_parser('score')
    summary.add_argument('runs', type=Path, nargs='+')
    args = parser.parse_args()
    try:
        if args.action == 'prepare':
            prepare(args.folder)
        elif args.action == 'run':
            collect(args.output, args.model, args.weights.resolve(), args.llama_cli.resolve())
        else:
            report = compare([policy.read_object(p) for p in args.runs])
            print(json.dumps(report, indent=2))
    except (OSError, KeyError, TypeError, ValueError, RecursionError, subprocess.SubprocessError):
        parser.error('incomplete, inconsistent or unreadable local experiment')


if __name__ == '__main__':
    main()
