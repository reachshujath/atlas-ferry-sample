"""Catalogue Links 1.0 | Compare WooCommerce upsell and cross-sell targets by SKU."""
import argparse
import csv
import io
import json
import unicodedata
from pathlib import Path

FIELDS = ('Upsells', 'Cross-sells')
DEMO = ("""ID,SKU,Upsells,Cross-sells
10,BAG,id:20,"ZIP, id:40"
20,PRO,,ZIP
30,ZIP,,
40,STRAP,,
""", """ID,SKU,Upsells,Cross-sells
91,BAG,id:20,"id:94, ZIP"
20,POUCH,,
92,PRO,,id:999
93,ZIP,,
94,STRAP,,
""")


def parse(stream, skipped=None):
    reader = csv.DictReader(stream, strict=True)
    headers = reader.fieldnames or []
    if len(set(headers)) != len(headers) or not {'ID', 'SKU', *FIELDS} <= set(headers):
        raise ValueError('Need unique headers including ID, SKU, Upsells and Cross-sells')
    ids, products, folded = {}, {}, set()
    for row in reader:
        where = f'Line {reader.line_num}: '
        if None in row or None in row.values():
            raise ValueError(where + 'wrong column count. Quote comma-separated link lists')
        key, sku = row['ID'], row['SKU']
        if not key.isascii() or not key.isdecimal() or key.startswith('0') or key in ids:
            raise ValueError(where + 'need a unique positive ID without leading zeros')
        ids[key] = sku
        if not sku:
            if skipped is None:
                raise ValueError(where + 'blank SKU. Assign a stable SKU or use --skip-blank')
            skipped.append(key)
            continue
        comparable = unicodedata.normalize('NFC', sku).casefold()
        if (sku != sku.strip() or comparable in folded or ',' in sku
                or comparable.startswith('id:') or not sku.isprintable()):
            raise ValueError(where + 'ambiguous SKU. Check commas, id: prefixes, spaces and duplicates')
        folded.add(comparable)
        products[sku] = {field: row[field] for field in FIELDS}
    if not products:
        raise ValueError('No products with usable SKUs')
    links = {}
    for sku, row in products.items():
        links[sku] = {}
        for field in FIELDS:
            resolved, problems = set(), []
            for token in row[field].split(',') if row[field] else []:
                token = token.strip()
                target = ids.get(token[3:]) if token.startswith('id:') else token
                if not token or not token.isprintable():
                    problems.append(['invalid reference', token])
                elif target == '':
                    problems.append(['target has blank SKU', token])
                elif target not in products:
                    problems.append(['unresolved', token])
                elif target in resolved:
                    problems.append(['duplicate', token])
                else:
                    if target == sku:
                        problems.append(['self', token])
                    resolved.add(target)
            links[sku][field] = (resolved, problems)
    return links


def load(path, skipped=None):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return parse(stream, skipped)


def compare(before, after):
    report = dict(missing_products=sorted(before.keys() - after.keys()),
                  new_products=sorted(after.keys() - before.keys()),
                  uncertain=[], changes=[])
    for sku in sorted(before.keys() | after.keys()):
        for field in FIELDS:
            issues = {name: data[sku][field][1] for name, data in [('before', before), ('after', after)]
                      if sku in data and data[sku][field][1]}
            if issues:
                report['uncertain'].append(dict(sku=sku, field=field, issues=issues))
            elif sku in before and sku in after:
                old = before[sku][field][0]
                new = after[sku][field][0]
                if old != new:
                    report['changes'].append(dict(sku=sku, field=field,
                                                  lost=sorted(old-new), gained=sorted(new-old)))
    return report


def show(r):
    quote = json.dumps
    print('Catalogue Links |', r['shared_skus'], 'shared SKUs |',
          r['compared_fields'], 'comparable fields')
    print(r['scope'])
    for side in ('before', 'after'):
        for key in r['skipped_ids'][side]:
            print('Skipped blank SKU in', side, '| ID', key)
        for sku in r['only_' + side]:
            print('Only in', side, '|', quote(sku, ensure_ascii=False))
    for x in r['changes']:
        print('Changed |', x['sku'], '|', x['field'], '| lost',
              quote(x['lost'], ensure_ascii=False), '| gained', quote(x['gained'], ensure_ascii=False))
    for x in r['uncertain']:
        for side, issues in x['issues'].items():
            print('Review |', x['sku'], '|', x['field'], '|', side, '|', quote(issues, ensure_ascii=False))
    if not r['compared_fields']:
        print('No fields could be compared. Check export scope and SKU identity.')
    elif not r['changes']:
        print('No differences in comparable fields.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exports', type=Path, nargs='*', metavar='CSV', help='before.csv after.csv')
    parser.add_argument('--demo', action='store_true', help='try the built-in migration')
    parser.add_argument('--skip-blank', action='store_true', help='list and exclude rows with blank SKUs')
    parser.add_argument('--json', action='store_true', help='write JSON to stdout')
    args = parser.parse_args()
    if len(args.exports) != (0 if args.demo else 2):
        parser.error('supply two CSV paths or use --demo alone')
    skipped = {'before': [], 'after': []}
    data = []
    for i, side in enumerate(skipped):
        try:
            target = skipped[side] if args.skip_blank else None
            data.append(parse(io.StringIO(DEMO[i]), target) if args.demo else load(args.exports[i], target))
        except (ValueError, OSError, csv.Error) as error:
            parser.error(f'{side}: {error}')
    before, after = data
    shared = before.keys() & after.keys()
    result = compare(before, after)
    result['only_before'] = result.pop('missing_products')
    result['only_after'] = result.pop('new_products')
    result['shared_skus'] = len(shared)
    result['skipped_ids'] = skipped
    result['compared_fields'] = len(shared)*2 - sum(x['sku'] in shared for x in result['uncertain'])
    result['scope'] = ('Export comparison only. One-sided SKUs do not prove additions or deletions. '
                       'Review uncertain fields separately.')
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        show(result)


if __name__ == '__main__':
    main()
