#!/usr/bin/env python3
"""Check a UTF-8 draft for private literals and common engineering quantities."""

import argparse
import re
import sys
import unicodedata
from decimal import Decimal
from pathlib import Path


def normalize(text):
    visible = ''.join(c for c in text if unicodedata.category(c) != 'Cf')
    return unicodedata.normalize('NFKC', visible).replace('−', '-')


# Compare magnitudes conservatively: SPICE often omits the physical unit.
SCALE = {'f': -15, 'p': -12, 'n': -9, 'u': -6, 'μ': -6, 'm': -3,
         'k': 3, 'meg': 6, 'g': 9, '': 0}
QUANTITY = re.compile(
    r'(?<![\w.])([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d{1,3})?)'
    r'\s*(meg|[fpnuμmkg])?(hz|ohm|Ω|db|°|[afvmw])?(?!\w)', re.IGNORECASE)


def magnitudes(text):
    for match in QUANTITY.finditer(text):
        number, prefix, unit = match.groups('')
        if not (prefix or unit or 'e' in number.lower()):
            continue
        # 'M' alone means milli in SPICE, but MHz means megahertz.
        exponent = 6 if prefix == 'M' and unit else SCALE[prefix.lower()]
        yield Decimal(number).scaleb(exponent)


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

    entries = {normalize(line).strip() for line in lines} - {''}
    candidate = normalize(candidate)
    if not entries or not candidate.strip() or '\0' in candidate or any('\0' in t for t in entries):
        print('Provide nonempty text files without NUL bytes.', file=sys.stderr)
        return 2

    terms = {entry.casefold() for entry in entries}
    values = {value for entry in entries if QUANTITY.fullmatch(entry) for value in magnitudes(entry)}
    hits = 0
    for number, line in enumerate(candidate.splitlines(), 1):
        folded = line.casefold()
        if any(term in folded for term in terms) or (values and not values.isdisjoint(magnitudes(line))):
            print(f'Known term on line {number}.')
            hits += 1
    if hits:
        return 1
    print('No listed terms found. Manual disclosure review still required.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
