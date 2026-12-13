"""Sale Window 1.0 | Review WooCommerce product CSV sale dates before import."""
# Free for personal and commercial use. AI-assisted development.
import argparse
import io
from collections import Counter
import csv
import json
import re
from datetime import date
from pathlib import Path
import sys

END = 'Date sale price ends'
START = 'Date sale price starts'


def classify(value):
    if not value:
        return 'blank'
    if value != value.strip():
        return 'check whitespace'
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value):
        return 'manual review'
    try:
        date.fromisoformat(value)
        return 'date only'
    except ValueError:
        return 'invalid calendar date'


DEMO = """ID,SKU,Date sale price starts,Date sale price ends,Sale price
1,BLUE,2026-12-18,2026-12-20,10
2,GREEN,2026-12-18,2026-12-21,12
3,RED,2026-12-22,2026-12-20,11
4,BLACK,,2026-12-20 17:30:00,9
5,WHITE,,,5
6,YELLOW,,,
"""
SCOPE = ("Site time. Compares legacy midnight with the announced 11.4 importer rule. "
         "No store inspection or edits. Verify your importer and campaign before acting.")


def audit(path, last=None):
    source = path.open(encoding='utf-8-sig', newline='') if path else io.StringIO(DEMO)
    with source as f:
        reader = csv.reader(f, strict=True)
        fields = next(reader, [])
        if END not in fields or len(set(fields)) != len(fields) or any(
                not h or h != h.strip() for h in fields):
            raise ValueError(f'use unique, nonempty headers without outer spaces, including "{END}"')
        seen = False
        for row in reader:
            if not row:
                continue
            if len(row) != len(fields) or any('\x00' in s for s in row):
                raise ValueError(f'bad record ending at line {reader.line_num}')
            seen = True
            data = dict(zip(fields, row))
            end = data[END]
            start = data.get(START, '')
            kind = classify(end)
            start_kind = classify(start)
            notes = []
            item = dict(line=reader.line_num, sku=data.get('SKU', ''), id=data.get('ID', ''),
                        start=start, end=end, category=kind, notes=notes)
            if kind == 'date only':
                item['previous_import_site_time'] = end+' 00:00:00'
                item['announced_11_4_site_time'] = end+' 23:59:59'
                if last is not None:
                    diff = (date.fromisoformat(end) - last).days
                    item['days_from_plan'] = diff
                    if diff == 1:
                        notes.append('one day after plan, check for a previous workaround')
                    elif diff:
                        notes.append(f'{diff:+d} days from plan')
                    else:
                        notes.append('matches planned final date')
                if start_kind == 'date only':
                    order = 'reversed' if start > end else 'same day' if start == end else 'in order'
                    item['date_order'] = order
                    if order != 'in order':
                        notes.append('start and end: '+order)
            elif kind == 'blank':
                if start or data.get('Sale price', '').strip():
                    notes.append('no end supplied, confirm open-ended sale')
            else:
                notes.append('inspect end field, no time comparison')
            if start_kind not in ('blank', 'date only'):
                notes.append('start: '+start_kind)
            if 'Sale price' in data and not data['Sale price'].strip() and (start or end):
                notes.append('date supplied without sale price')
            yield item
        if not seen:
            raise ValueError('no product records')


def main():
    cli = argparse.ArgumentParser(description=__doc__, epilog=SCOPE)
    cli.add_argument('file', nargs='?', type=Path, help='UTF-8 product CSV')
    cli.add_argument('--demo', action='store_true', help='run six sample rows')
    cli.add_argument('--last-day', help='intended last sale day in site time, YYYY-MM-DD')
    cli.add_argument('--json', action='store_true', help='include all rows and both site times')
    args = cli.parse_args()
    if args.demo == bool(args.file):
        cli.error('provide a file or use --demo')
    if args.last_day is not None and classify(args.last_day) != 'date only':
        cli.error('expected a real calendar date YYYY-MM-DD for --last-day')
    last = date.fromisoformat(args.last_day) if args.last_day else None
    try:
        rows = list(audit(args.file, last))
    except (OSError, ValueError, csv.Error) as exc:
        cli.exit(2, ascii(str(exc))+'\n')
    counts = Counter(r['category'] for r in rows)
    review = [r for r in rows if r['category'] != 'blank' or r['notes']]
    if args.json:
        print(json.dumps(dict(scope=SCOPE, last_day=args.last_day, counts=counts,
                              review_count=len(review), rows=rows), indent=2))
    else:
        print(f"Sale Window | {len(rows)} rows | {counts['date only']} date-only ends | {len(review)} to review")
        print(SCOPE)
        if last:
            print('Planned last day:', last)
        if counts['date only']:
            print('Date-only ends: 00:00:00 -> 23:59:59 on the listed date.')
        for r in review:
            print(f"Line {r['line']} | ID {ascii(r['id'])} | SKU {ascii(r['sku'])} | "
                  f"{ascii(r['end'])} ({r['category']})", *r['notes'], sep=' | ')
    return int(bool(review))


if __name__ == '__main__':
    sys.exit(main())
