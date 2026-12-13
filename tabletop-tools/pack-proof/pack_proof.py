"""Pack Proof 1.0 | Compare repeat probabilities for tabletop playtest packs."""
import argparse
import csv
import io
import json
from collections import defaultdict
from fractions import Fraction
from math import comb
from pathlib import Path

DEMO = """class,draws,face,entries
Paths,2,River,2
Paths,2,Ridge,1
Paths,2,Grove,1
Camp,1,Fire,1
Camp,1,Tent,1
"""


def group(frequencies, draws, replacement):
    """Map extra copies to exact probabilities within one class."""
    total = sum(frequencies)
    if draws > total and not replacement:
        raise ValueError('Not enough entries for distinct draws')
    # State = (number allocated, number of different faces).
    # Count ordered sequences with replacement, subsets otherwise.
    ways = {(0, 0): 1}
    for weight in frequencies:
        nxt = defaultdict(int)
        for (used, distinct), count in ways.items():
            limit = draws - used
            if not replacement:
                limit = min(limit, weight)
            for n in range(limit + 1):
                # Insert n copies into a previous sequence, or choose n entries.
                factor = comb(used + n, n) * weight**n if replacement else comb(weight, n)
                nxt[used + n, distinct + int(n > 0)] += count * factor
        ways = nxt
    denom = total**draws if replacement else comb(total, draws)
    return {draws - k: Fraction(v, denom) for (n, k), v in ways.items() if n == draws}


def parse(stream):
    rows = csv.reader(stream, strict=True)
    if next(rows, None) != ['class', 'draws', 'face', 'entries']:
        raise ValueError('Expected header class,draws,face,entries')
    groups = defaultdict(list)
    sizes = {}
    seen = set()
    for row in rows:
        where = f'Line {rows.line_num}: '
        if len(row) != 4 or any(not x or x.strip() != x or not x.isprintable() for x in row):
            raise ValueError(where + 'use four nonempty fields without padding or controls')
        label, n, face, w = row
        if max(len(label), len(face)) > 80:
            raise ValueError(where + 'keep class and face names within 80 characters')
        if face in seen:
            raise ValueError(where + 'use one row per face across all classes')
        if not all(x.isascii() and x.isdecimal() and len(x) <= 4 and 0 < int(x) <= 1000
                   for x in [n, w]):
            raise ValueError(where + 'use positive integers of up to four digits, maximum 1000')
        if sizes.setdefault(label, int(n)) != int(n):
            raise ValueError(where + 'draws must agree within ' + label)
        groups[label].append(int(w))
        seen.add(face)
        if len(groups) > 5 or sum(sizes.values()) > 18 or len(seen) > 500:
            raise ValueError(where + 'limit is 5 classes, 18 draws total and 500 faces')
    if not groups:
        raise ValueError('Add at least one card face')
    return groups, sizes


def model(groups, sizes, replacement):
    result = {0: Fraction(1)}
    details = {}
    for label, weights in groups.items():
        draws = sizes[label]
        if not replacement and draws > sum(weights):
            raise ValueError(f'{label} needs {draws} draws but has only {sum(weights)} entries')
        distribution = group(weights, draws, replacement)
        details[label] = 1 - distribution.get(0, Fraction(0))
        combined = defaultdict(Fraction)
        for a, p in result.items():
            for b, q in distribution.items():
                combined[a + b] += p * q
        result = dict(combined)
    return result, details


def report(groups, sizes):
    report_data = {'cards': sum(sizes.values())}
    for mode, replace in [('without_replacement', False), ('with_replacement', True)]:
        try:
            dist, details = model(groups, sizes, replace)
        except ValueError as error:
            report_data[mode] = {'unavailable': str(error)}
            continue
        report_data[mode] = {
            'any_repeat': 1 - dist.get(0, Fraction(0)),
            'expected_distinct_faces': report_data['cards'] - sum(n*p for n, p in dist.items()),
            'repeat_by_class': details,
            'extra_copies': dict(sorted(dist.items())),
        }
    return report_data


def percent(p):
    if 0 < p < Fraction(1, 10000):
        return '<0.01%'
    if Fraction(9999, 10000) < p < 1:
        return '>99.99%'
    return f'{float(p):.2%}'


def show(data):
    print(f"Pack Proof | {data['cards']} cards | Independent classes, uniform entry draws")
    for key in ('without_replacement', 'with_replacement'):
        info = data[key]
        print()
        print(key.replace('_', ' ').capitalize())
        if 'unavailable' in info:
            print('  Unavailable:', info['unavailable'])
            continue
        risk = info['any_repeat']
        print(f'  At least one repeat: {percent(risk)} ({risk})')
        print(f"  Expected distinct faces: {float(info['expected_distinct_faces']):.3f}")
        for label, value in info['repeat_by_class'].items():
            print(f'    {label} | repeat within class: {percent(value)}')
        print('  Extra copies  Probability')
        for count, p in info['extra_copies'].items():
            print(f'  {count:>12}  {percent(p):>10}  ({p})')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('csv', type=Path, nargs='?', help='UTF-8 deck recipe')
    source.add_argument('--demo', action='store_true', help='try the example recipe')
    parser.add_argument('--json', action='store_true', help='exact rational values as strings')
    args = parser.parse_args()
    try:
        if args.demo:
            recipe = parse(io.StringIO(DEMO))
        else:
            with args.csv.open(encoding='utf-8-sig', newline='') as stream:
                recipe = parse(stream)
        data = report(*recipe)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(data, indent=2, default=str))
    else:
        show(data)


if __name__ == '__main__':
    main()
