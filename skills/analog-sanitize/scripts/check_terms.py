#!/usr/bin/env python3
"""Check one UTF-8 candidate against private terms, without printing either."""

import argparse
import sys
import unicodedata
from pathlib import Path


def normalize(text):
    return unicodedata.normalize('NFKC', text).casefold()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--terms', type=Path, required=True, help='one private literal per line')
    parser.add_argument('candidate', type=Path, help='one proposed text handoff')
    args = parser.parse_args()
    try:
        lines = args.terms.read_text(encoding='utf-8-sig').splitlines()
        candidate = args.candidate.read_text(encoding='utf-8-sig')
    except (OSError, UnicodeError):
        print('Cannot read both inputs as UTF-8 text.', file=sys.stderr)
        return 2

    terms = {normalize(line.strip()) for line in lines if line.strip()}
    if not terms or not candidate.strip() or '\0' in candidate or any('\0' in t for t in terms):
        print('Provide nonempty text files without NUL bytes.', file=sys.stderr)
        return 2

    hits = 0
    for number, line in enumerate(candidate.splitlines(), 1):
        normalized = normalize(line)
        if any(term in normalized for term in terms):
            print(f'Known term on line {number}.')
            hits += 1
    if hits:
        return 1
    print('No listed terms found. Manual disclosure review still required.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
