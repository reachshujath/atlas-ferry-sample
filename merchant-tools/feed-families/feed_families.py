"""Feed Families 1.0 | Review normalized product variant tables offline."""
import argparse
import csv
import io
import json
from collections import defaultdict
from unicodedata import normalize

STANDARD = ('color','size','pattern','material','gender','age_group')

def key(s):
    return normalize('NFC', s.casefold())

def inspect_feed(file, delimiter=","):
    source = csv.reader(file, delimiter=delimiter, strict=True)
    header = [h.strip() for h in next(source, [])]
    if len(header)>24 or any(len(h)>64 or not h.isprintable() for h in header):
        raise ValueError("Use up to 24 columns with printable headers up to 64 characters")
    required = {'id','item_group_id'}
    if not required.issubset(header) or len(set(header)) != len(header):
        raise ValueError("Require unique headers including id and item_group_id")
    extra = set(header) - required - set(STANDARD)
    if any(not (h.startswith('option_') and h[7:].isidentifier()) for h in extra):
        raise ValueError("Use a normalized table with one option_NAME column per custom property")
    axes = [a for a in STANDARD if a in header] + sorted(extra)
    if not axes:
        raise ValueError("No option fields supplied")
    groups = defaultdict(list)
    seen, ungrouped = set(), 0
    for line, row in enumerate(source,2):
        if line > 30001 or any(len(v)>256 for v in row):
            raise ValueError("Limit 30,000 products and 256 characters per value")
        if len(row)!=len(header) or any(not s.isprintable() for s in row):
            raise ValueError(f"Bad width or control character in record {line}")
        product = dict(zip(header, (s.strip() for s in row)))
        sku, group = product['id'], product['item_group_id']
        if not sku or sku in seen:
            raise ValueError(f"Missing or repeated product id in record {line}")
        seen.add(sku)
        if group:
            groups[group].append(product)
        else:
            ungrouped += 1
    if not seen:
        raise ValueError('Empty table')
    spellings = defaultdict(list)
    reports = []
    singles = 0
    for name, items in sorted(groups.items()):
        spellings[key(name)].append(name)
        if len(items)==1:
            singles += 1
            continue
        used = [a for a in axes if any(i[a] for i in items)]
        missing = {}
        complete = defaultdict(list)
        for p in items:
            absent = [a for a in used if not p[a]]
            if absent:
                missing[p['id']] = absent
            elif used:
                complete[tuple(key(p[a]) for a in used)].append(p['id'])
        overlaps = sorted(sorted(ids) for ids in complete.values() if len(ids)>1)
        if missing or overlaps or not used:
            reports.append(dict(group=name, fields=used, missing=missing,
                                repeated=overlaps, no_evidence=not used, ids=sorted(p["id"] for p in items) if not used else []))
    return dict(empty_groups=sum(g["no_evidence"] for g in reports),
                incomplete_products=sum(len(g["missing"]) for g in reports),
                repeated_sets=sum(len(g["repeated"]) for g in reports),
                rows=len(seen), ungrouped=ungrouped, singletons=singles,
                compared=len(groups)-singles, review=reports,
                check_case=[v for v in spellings.values() if len(v)>1])


DEMO = """id,item_group_id,color,size,option_memory
001,Tee,Navy,M,
002,Tee,Navy,L,
003,Tee,navy,M,
004,Tee,Rust,,
005,Phone,Black,,128GB
006,Phone,Black,,256GB
007,Bag,,,
008,Bag,,,
009,,White,,
"""


def render(result):
    quote = json.dumps
    print("Feed Families | Review against your source catalogue before editing.")
    print("Products {rows} | Ungrouped {ungrouped} | Singletons {singletons}".format(**result))
    print("Multi-product groups {compared} | No option data {empty_groups}".format(**result))
    print("Incomplete products {incomplete_products} | Repeated sets {repeated_sets}".format(**result))
    for names in result['check_case']:
        print("Check similar group IDs (kept separate)", quote(names))
    for group in result['review']:
        print("\nGroup", quote(group['group']))
        if group['no_evidence']:
            print("  No option evidence for", quote(group['ids']))
            continue
        print("  Compared fields", quote(group['fields']))
        for sku, fields in group['missing'].items():
            print("  Missing for", quote(sku), quote(fields))
        for ids in group['repeated']:
            print("  Same complete options for", quote(ids))
    if result['compared'] == result['empty_groups']:
        print("No multi-product group supplied any option values.")
    print("Only supplied fields are checked. Review missing dimensions separately.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("file", nargs="?", help="Normalized UTF-8 CSV, or TSV with --tsv")
    parser.add_argument("--demo",action="store_true",help="Try a built-in feed")
    parser.add_argument("--tsv",action="store_true",help="Read tab-separated input")
    parser.add_argument("--json",action="store_true",help="Print a JSON report")
    args = parser.parse_args()
    if args.demo == bool(args.file) or (args.demo and args.tsv):
        parser.error("Supply one file or use --demo alone with optional --json")
    try:
        data = DEMO
        if args.file:
            limit = 4 * 1024 * 1024
            with open(args.file, 'rb') as stream:
                raw = stream.read(limit+1)
            if len(raw)>limit:
                raise ValueError("File exceeds 4 MiB")
            data = raw.decode("utf-8-sig")
        result = inspect_feed(io.StringIO(data, newline=""), "\t" if args.tsv else ",")
    except (csv.Error, ValueError, OSError) as exc:
        parser.error(ascii(str(exc)))
    if args.json:
        print(json.dumps(result, sort_keys=True))
    else:
        render(result)


if __name__ == '__main__':
    main()
