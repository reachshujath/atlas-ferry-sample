"""Download Continuity 1.0. Compare WooCommerce catalogue exports without exposing file addresses."""
from pathlib import Path
import csv
import json
import re
import sys
import io
import stat


def snapshot(stream):
    reader = csv.reader(stream, strict=True)
    labels = next(reader, [])
    if len(labels)>512 or any(not label.strip() or '\x00' in label for label in labels):
        raise ValueError('invalid header or more than 512 columns')
    if len(set(labels)) != len(labels) or 'ID' not in labels:
        raise ValueError('need unique headers including ID')
    columns = {}
    for label in labels:
        match = re.fullmatch(r'Download ([1-9][0-9]?) (ID|name|URL)', label)
        if match:
            slot, field = match.groups()
            columns.setdefault(int(slot), {})[field] = label
        elif re.match(r'Download [0-9]', label, re.I):
            raise ValueError('unexpected numbered download column')
    if not columns or any(set(c) != {'ID', 'name', 'URL'} for c in columns.values()):
        raise ValueError('need complete numbered ID, name and URL columns')
    if sorted(columns) != list(range(1, len(columns)+1)):
        raise ValueError('numbered download columns must start at 1 with no gaps')
    products = {}
    total = 0
    for line, values in enumerate(reader, 2):
        if line > 50001 or any('\x00' in v for v in values):
            raise ValueError('over 50000 products or unexpected NUL character')
        if len(values) != len(labels):
            raise ValueError(f'row {line} has wrong field count')
        row = dict(zip(labels, values))
        product = row['ID']
        if not re.fullmatch('[1-9][0-9]{0,18}', product) or product in products:
            raise ValueError(f'row {line} has duplicate or invalid product ID')
        files = products[product] = {}
        for slot, fields in columns.items():
            key, name, url = [row[fields[k]] for k in ('ID','name','URL')]
            if not (key or name or url):
                continue
            total += 1
            if total > 25000:
                raise ValueError('more than 25000 downloads in one export')
            if not key or len(key)>256 or any(ord(c)<32 for c in key) or key != key.strip() or key in files or not url.strip():
                raise ValueError(f'row {line}, slot {slot} has incomplete or duplicate download identity')
            files[key] = (slot, name, url)
    if not products:
        raise ValueError('no products')
    return products


def compare(before, after):
    # Download IDs are scoped to a single product. Never print their values or URLs.
    for product in sorted(before.keys() | after.keys(), key=int):
        old, new = before.get(product), after.get(product)
        if not old and not new:
            continue
        if old is None or new is None:
            yield dict(product=product, state='product only in second export' if old is None else 'product only in first export')
            continue
        for key, (slot, name, url) in sorted(old.items(), key=lambda kv:kv[1][0]):
            if key not in new:
                matches = sorted(v[0] for v in new.values() if v[2]==url)
                yield dict(product=product, old=slot, state='ID absent in second export', same_address_slots=matches)
                continue
            target, label, addr = new[key]
            changes = [k for k,flag in [('address',url!=addr),('label',name!=label),('position',slot!=target)] if flag]
            yield dict(product=product, old=slot, new=target, state='ID retained', changes=changes)
        for key, record in sorted(new.items(), key=lambda kv:kv[1][0]):
            if key not in old:
                yield dict(product=product, new=record[0], state='ID only in second export')


LIMIT = 16 * 1024 * 1024
DEMO = """ID,Download 1 ID,Download 1 name,Download 1 URL
101,a,Book,v1.pdf
102,b,Guide,guide.pdf
"""


def load(path):
    if not stat.S_ISREG(Path(path).stat().st_mode):
        raise ValueError('select a regular CSV file')
    with Path(path).open('rb') as f:
        data = f.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError('file exceeds 16 MiB')
    return snapshot(io.StringIO(data.decode('utf-8-sig'), newline=''))


def report(before, after):
    common = before.keys() & after.keys()
    warnings = []
    if not common:
        warnings.append('No shared product IDs. No comparison possible.')
    elif not any(before[p] or after[p] for p in common):
        warnings.append('No downloads on shared products. No comparison possible.')
    elif not any(before[p] and after[p] for p in common):
        warnings.append('No shared product has downloads in both exports. Check scope.')
    if before.keys() != after.keys():
        warnings.append('Product sets differ. Check filters before inferring removal.')
    if not all(any(x.values()) for x in (before, after)):
        warnings.append('At least one export contains no download entries.')
    rows = list(compare(before, after))
    counts = dict(first_products=len(before), second_products=len(after),
                  shared_products=len(common), unchanged=0, changed=0, absent=0,
                  added=0, one_sided_products_with_files=0)
    for row in rows:
        if row['state']=='ID retained':
            counts['changed' if row['changes'] else 'unchanged'] += 1
        elif 'old' in row:
            counts['absent'] += 1
        elif 'new' in row:
            counts['added'] += 1
        else:
            counts['one_sided_products_with_files'] += 1
    return dict(scope='Catalogue only. Confirm both exports came from the same store. Buyer access is untested.',
                counts=counts, warnings=warnings, records=rows)


def render(data):
    print(data['scope'])
    for warning in data['warnings']:
        print('WARNING -', warning)
    for k,v in data['counts'].items():
        print(k.replace('_',' ').capitalize(), v)
    for row in data['records']:
        if row.get('changes') == []:
            continue
        slots = f"{row.get('old','-')} -> {row.get('new','-')}"
        detail = ', '.join(row.get('changes', []))
        if row.get('same_address_slots'):
            detail = 'same address in second slot(s) ' + ', '.join(map(str,row['same_address_slots']))
        print('Product', row['product'], '| slots', slots, '|', row['state'], detail)


def main(args):
    if args in (['--help'], ['-h']):
        print('python download_continuity.py (--demo | before.csv after.csv) [--json]')
        return 0
    raw = args[-1:] == ['--json']
    if raw:
        args = args[:-1]
    stage = 'input'
    try:
        if args == ['--demo']:
            first = snapshot(io.StringIO(DEMO))
            second = snapshot(io.StringIO(DEMO.replace('v1','v2').replace('102,b','102,c')))
        elif len(args)==2 and all(not a.startswith('-') for a in args):
            stage = 'first export'
            first = load(args[0])
            stage = 'second export'
            if Path(args[0]).samefile(args[1]):
                raise ValueError('select two different files')
            second = load(args[1])
        else:
            raise ValueError('use --demo or two CSV paths, optionally followed by --json')
        data = report(first,second)
    except (OSError, UnicodeError, csv.Error, ValueError, OverflowError) as exc:
        message = str(exc) if type(exc) is ValueError else 'check file access, UTF-8, CSV quoting and field length'
        print('Cannot read', stage, '-', message, file=sys.stderr)
        return 2
    if raw:
        print(json.dumps(data, indent=2))
    else:
        render(data)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
