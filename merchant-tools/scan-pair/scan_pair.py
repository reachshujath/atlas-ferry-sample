"""Scan Pair 1.0 | Compare shelf test scans with a catalogue, offline."""
import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys


def problem(digits, gtin8=False):
    if not digits:
        return 'empty'
    if not digits.isascii() or not digits.isdecimal():
        return 'expected ASCII digits'
    if len(digits) not in (8, 12, 13, 14):
        return f'unsupported length {len(digits)}'
    if set(digits) == {'0'}:
        return 'all zeros'
    if len(digits) == 8 and not gtin8:
        return 'confirm GTIN-8 or expand UPC-E'
    if sum(int(d) * (3 if i % 2 else 1)
           for i, d in enumerate(reversed(digits))) % 10:
        return 'bad check digit'
    return ''


def gtin(digits, gtin8=False):
    return None if problem(digits, gtin8) else digits.zfill(14)


def read(path, header):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = csv.reader(f, strict=True)
        if next(rows, []) != header:
            raise ValueError(f'{path.name} needs the header ' + ','.join(header))
        for row in rows:
            if (len(row) != 2 or not row[0] or row[0].strip() != row[0]
                    or any(not v.isprintable() for v in row)):
                raise ValueError(f'{path.name} line {rows.line_num} needs two printable fields and a clean SKU')
            yield row


def audit(catalogue, samples, gtin8=False):
    by_sku, excluded = {}, {}
    by_value = defaultdict(list)
    for sku, code in catalogue:
        if sku in by_sku:
            raise ValueError('Duplicate SKU ' + repr(sku))
        by_sku[sku] = code
        reason = problem(code, gtin8)
        if reason:
            excluded[sku] = reason
        else:
            by_value[code.zfill(14)].append(sku)
    if not by_sku:
        raise ValueError('No products')
    results = []
    for sku, scan in samples:
        reason = problem(scan, gtin8)
        candidates = [] if reason else by_value.get(scan.zfill(14), [])
        if sku not in by_sku:
            state = 'unknown expected SKU'
        elif sku in excluded:
            state = 'confirm catalogue format' if excluded[sku].startswith('confirm') else 'invalid catalogue GTIN'
        elif not scan:
            state = 'empty scan'
        elif reason:
            state = 'confirm scan format' if reason.startswith('confirm') else 'invalid scan'
        elif len(candidates) > 1:
            state = 'ambiguous'
        elif not candidates:
            state = 'unlisted scan'
        elif candidates[0] != sku:
            state = 'different SKU'
        elif scan == by_sku[sku]:
            state = 'exact'
        else:
            state = 'padding difference'
        results.append(dict(expected_sku=sku, expected_code=by_sku.get(sku),
                            scan=scan, candidates=candidates, state=state, scan_issue=reason))
    if not results:
        raise ValueError('No scans')
    return dict(products=len(by_sku), invalid_skus=list(excluded), exclusions=excluded,
                collisions=[v for v in by_value.values() if len(v) > 1], samples=results)


def report(data):
    rows = data['samples']
    exact = sum(row['state'] == 'exact' for row in rows)
    print(f"Scan Pair 1.0 | {data['products']} products | {len(rows)} scans | {exact} exact | {len(rows)-exact} to review")
    for sku, issue in data['exclusions'].items():
        print(f'Excluded {sku!r} | {issue}')
    for collision in data['collisions']:
        print('Shared code |', repr(collision))
    for i, row in enumerate(rows, 1):
        print(f"{i}. {row['expected_sku']!r} | {row['state']} | expected {row['expected_code']!r}"
              f" | scanned {row['scan']!r} | matches {row['candidates']!r}"
              + (' | ' + row['scan_issue'] if row['scan_issue'] else ''))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('catalogue', type=Path, nargs='?', help='CSV with SKU,GTIN')
    p.add_argument('samples', type=Path, nargs='?', help='CSV with expected_sku,scan')
    p.add_argument('--demo', action='store_true', help='run a built-in example without files')
    p.add_argument('--gtin8', action='store_true', help='all eight-digit values are confirmed GTIN-8')
    p.add_argument('--json', action='store_true', help='print a JSON report')
    args = p.parse_args()
    if args.demo and not args.catalogue:
        products = [('RED', '036000291452'), ('BLUE', '4006381333931')]
        scans = [('RED', '036000291452'), ('RED', '0036000291452'),
                 ('RED', '36000291452'), ('BLUE', '036000291452')]
    elif not args.demo and args.catalogue and args.samples:
        products = read(args.catalogue, ['SKU', 'GTIN'])
        scans = read(args.samples, ['expected_sku', 'scan'])
    else:
        p.error('provide both CSV files or use --demo alone')
    try:
        data = audit(products, scans, args.gtin8)
    except (ValueError, OSError, csv.Error) as exc:
        p.error(str(exc))
    if args.json:
        print(json.dumps(data, indent=2))
    else:
        report(data)


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='backslashreplace')
    main()
