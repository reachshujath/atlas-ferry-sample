"""Form Tally 1.0 | Review four-choice item totals across shuffled test forms."""
import argparse
import csv
import io
import json
from pathlib import Path
from collections import Counter

HEADER = 'form,position,item,order,key,A,B,C,D,blank'
DEMO = HEADER + """
Blue,1,Area,ABCD,B,2,6,1,0,1
Blue,2,Ratio,ABCD,A,4,4,1,1,0
Gold,1,Ratio,BDAC,A,1,0,3,0,1
Gold,2,Area,BACD,B,4,0,0,1,0
"""


def tally(stream):
    groups, positions, items, totals = {}, {}, {}, {}
    rows = csv.reader(stream, strict=True)
    if next(rows, []) != HEADER.split(','):
        raise ValueError('expected header ' + HEADER)
    for row in rows:
        where = f'line {rows.line_num} — '
        if len(row) != 10 or any(not x or x != x.strip() or not x.isprintable() for x in row):
            raise ValueError(where + 'use 10 nonempty fields without padding or control characters')
        form, pos, item, order, key, *nums = row
        if sorted(order) != list('ABCD') or key not in list('ABCD'):
            raise ValueError(where + 'order must permute ABCD and key must be one original letter')
        if not all(n.isascii() and n.isdecimal() and len(n) <= 9 for n in nums + [pos]) or int(pos) < 1:
            raise ValueError(where + 'use a positive position and nonnegative counts (1–9 digits)')
        counts = list(map(int, nums))
        total = sum(counts)
        if not total or totals.setdefault(form, total) != total:
            raise ValueError(where + 'each form needs a consistent positive total including blanks')
        slots = positions.setdefault(form, set())
        seen = items.setdefault(form, set())
        if int(pos) in slots or item in seen:
            raise ValueError(where + 'repeated position or item within form')
        slots.add(int(pos))
        seen.add(item)
        g = groups.setdefault(item, dict(key=key, choices=Counter(), blank=0))
        if g['key'] != key:
            raise ValueError(where + 'conflicting original keys for ' + item)
        g['choices'].update(dict(zip(order, counts[:4])))
        g['blank'] += counts[4]
    if len(items) < 2:
        raise ValueError('supply at least two forms')
    for form, seen in items.items():
        missing = groups.keys() - seen
        if missing:
            raise ValueError(f'{form} is missing items: ' + ', '.join(sorted(missing)))
        if positions[form] != set(range(1, len(seen) + 1)):
            raise ValueError(f'{form} needs positions 1 through {len(seen)}')
    for g in groups.values():
        g['total'] = sum(g['choices'].values()) + g['blank']
        g['correct'] = g['choices'][g['key']]
        g['percent_including_blanks'] = round(100 * g['correct'] / g['total'], 2)
    return groups


def combine(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return tally(stream)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('csv', type=Path, nargs='?', help='UTF-8 counts file')
    source.add_argument('--demo', action='store_true', help='run a two-form example')
    parser.add_argument('--json', action='store_true', help='write machine-readable results to stdout')
    args = parser.parse_args()
    try:
        groups = tally(io.StringIO(DEMO)) if args.demo else combine(args.csv)
    except (ValueError, csv.Error, OSError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(groups, indent=2, sort_keys=True))
        return
    print('Original choices | Correct percentages include blanks')
    for item, g in sorted(groups.items()):
        choices = '  '.join(f"{letter}={g['choices'][letter]}" for letter in 'ABCD')
        print(f"{item}  {choices}  blank={g['blank']}  |  key {g['key']}  "
              f"{g['correct']}/{g['total']} ({g['percent_including_blanks']:.2f}%)")


if __name__ == '__main__':
    main()
