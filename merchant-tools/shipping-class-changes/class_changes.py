"""Compare recorded shipping-class values in two WooCommerce product exports."""
import argparse
import csv
import json
from html import escape
from pathlib import Path


def read_snapshot(path):
    products = {}
    with path.open(encoding='utf-8-sig', newline='') as src:
        reader = csv.DictReader(src, strict=True)
        required = {'ID', 'Shipping class'}
        fields = reader.fieldnames or []
        if not required.issubset(fields) or len(set(fields)) != len(fields):
            raise ValueError(f'{path}: expected unique headers including ID and Shipping class')
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f'{path}: incomplete or oversized record near line {reader.line_num}')
            key = row['ID'].strip()
            if not key.isascii() or not key.isdigit() or int(key) < 1:
                raise ValueError(f'{path}: invalid ID near line {reader.line_num}')
            key = int(key)
            if key in products:
                raise ValueError(f'{path}: repeated ID {key}')
            products[key] = row['Shipping class']
    return products


def compare(before, after):
    changes = []
    for key in sorted(before.keys() | after.keys()):
        old, new = before.get(key), after.get(key)
        if old != new:
            if old is None:
                state = 'only in second export'
            elif new is None:
                state = 'only in first export'
            else:
                state = 'class value changed'
            changes.append(dict(id=key, status=state, before=old, after=new))
    return changes


def worksheet(before, after, changes):
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8">',
             '<title>Shipping Class Changes</title><style>body{font:16px system-ui;margin:4%}'
             'table{border-collapse:collapse;width:100%}td,th{border:1px solid #888;'
             'padding:.5em;text-align:left;overflow-wrap:anywhere}tr{break-inside:avoid}</style>',
             '<h1>Shipping Class Changes</h1>',
             f'<p>First export: {len(before)} IDs. Second export: {len(after)} IDs. '
             f'Rows to review: {len(changes)}.</p>',
             '<p>Check export filters for IDs present in only one file. For variations, '
             'check the parent class in WooCommerce before interpreting a blank.</p>']
    if changes:
        parts.append('<table><thead><tr><th>Product ID</th><th>Finding</th>'
                     '<th>First export</th><th>Second export</th><th>Checked</th></tr></thead><tbody>')
        for row in changes:
            parts.append(f'<tr><td>{row["id"]}</td><td>{row["status"]}</td>')
            for field in ('before', 'after'):
                value = row[field]
                if value is None:
                    cell = '<em>ID absent</em>'
                elif value == '':
                    cell = '<em>Blank class</em>'
                else:
                    cell = '<code>' + escape(value) + '</code>'
                parts.append('<td>' + cell + '</td>')
            parts.append('<td></td></tr>')
        parts.append('</tbody></table>')
    else:
        parts.append('<p>The recorded class values and ID sets match.</p>')
    return ''.join(parts) + '</html>'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('--worksheet', type=Path, help='write a printable HTML report to a new file')
    args = parser.parse_args()
    try:
        if args.before.samefile(args.after):
            parser.error('choose two separate export files')
        before = read_snapshot(args.before)
        after = read_snapshot(args.after)
        changes = compare(before, after)
        if args.worksheet:
            report = worksheet(before, after, changes)
            with args.worksheet.open('x', encoding='utf-8') as out:
                out.write(report)
        else:
            print(json.dumps(changes, indent=2))
    except (OSError, ValueError, csv.Error) as e:
        parser.exit(2, f'{e}\n')
