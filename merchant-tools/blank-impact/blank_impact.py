"""Product-level Shopify CSV review core. Exact headers and handles only."""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path
import io
import re

FIELDS = ('Vendor', 'Description', 'Type', 'Tags', 'SEO title', 'SEO description')
ALIASES = {'Handle':'URL handle', 'Body (HTML)':'Description',
           'SEO Title':'SEO title', 'SEO Description':'SEO description'}


def parse(data):
    if not isinstance(data, bytes) or len(data)>4_000_000 or b'\0' in data:
        raise ValueError('Expected a UTF-8 product CSV up to 4 MB without nulls')
    reader = csv.reader(io.StringIO(data.decode('utf-8-sig'),newline=''),strict=True)
    raw = next(reader, [])
    if not 2 <= len(raw) <= 200 or any(len(x)>255 for x in raw):
        raise ValueError("Expected 2 to 200 columns with short names")
    header = [ALIASES.get(x,x) for x in raw]
    if (len(set(x.casefold() for x in header))!=len(header) or len(header)>200 or
        any(not x.strip() or x.strip()!=x for x in header) or
        not {'Title','URL handle'} <= set(header)):
        raise ValueError('Check required, repeated or padded column names')
    expected = {k.casefold() for k in (*FIELDS,*ALIASES)}
    if any(k.casefold() in expected and k not in FIELDS and k!='URL handle' for k in header):
        raise ValueError('Unrecognized header capitalization')
    records = {}
    last = None
    for i,row in enumerate(reader,2):
        if i>20001 or len(row)!=len(header):
            raise ValueError(f'Check record {i} width or 20000 record limit')
        d = dict(zip(header,row))
        h = d['URL handle']
        if not re.fullmatch('[a-z0-9-]{1,255}',h):
            raise ValueError(f'Unsupported handle at record {i}')
        if h in records:
            if h!=last or d['Title'].strip() or any(d.get(k,'').strip() for k in FIELDS):
                raise ValueError(f'Ambiguous repeated product at record {i}')
            continue
        if not d['Title'].strip():
            raise ValueError(f'Missing first title at record {i}')
        records[h] = (i,{k:d[k] for k in FIELDS if k in d})
        last=h
    if not records:
        raise ValueError('No products')
    return records, set(header)


def checked(data, label):
    try:
        return parse(data)
    except UnicodeDecodeError:
        raise ValueError(f"{label}: expected UTF-8") from None
    except csv.Error:
        raise ValueError(f"{label}: check CSV quoting and field length") from None
    except ValueError as exc:
        raise ValueError(f"{label}: {exc}") from None


def review(original, proposed):
    before,old=checked(original, "Current")
    after,new=checked(proposed, "Proposed")
    flags=[]
    for handle,(i,values) in after.items():
        if handle not in before:
            flags.append((i,handle,None,'unmatched'))
            continue
        for key,value in values.items():
            if not value.strip():
                if key not in old:
                    flags.append((i,handle,key,'baseline missing'))
                elif before[handle][1][key].strip():
                    flags.append((i,handle,key,'whitespace' if value else 'blank'))
    return dict(omitted=[k for k in FIELDS if k not in new],
                matched=len(after.keys() & before.keys()),flags=flags)


def read_file(path, label):
    try:
        if not path.is_file():
            raise ValueError(f"{label}: choose a regular file")
        with path.open("rb") as source:
            return source.read(4_000_001)
    except OSError:
        raise ValueError(f"{label}: could not read file") from None


def report(original, proposed):
    result = review(original, proposed)
    flags = result.pop("flags")
    result["findings"] = [
        dict(record=i, handle=h, field=key, reason=reason)
        for i, h, key, reason in flags
    ]
    result["counts"] = dict(Counter(reason for _, _, _, reason in flags))
    result["scope"] = "Six product fields only. No variant or import safety verdict."
    return result


def main():
    parser = argparse.ArgumentParser(description="Review Shopify overwrite blanks offline")
    parser.add_argument("current", type=Path, help="fresh product export")
    parser.add_argument("proposed", type=Path, help="proposed product update")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = parser.parse_args()
    try:
        output = report(read_file(args.current, "Current"),
                        read_file(args.proposed, "Proposed"))
    except ValueError as exc:
        print("Cannot compare:", exc, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(output, indent=2))
    else:
        print("BLANK IMPACT 1.0 |", output["scope"])
        print("Matched products:", output["matched"])
        print("Omitted from proposal:", ", ".join(output["omitted"]) or "none")
        print("Findings:", len(output["findings"]))
        for item in output["findings"]:
            print("Record", item["record"], "|", item["handle"], "|",
                  item["field"] or "product", "|", item["reason"])
        if output["findings"]:
            print("Check intentional clears, missing evidence and unmatched handles before import.")
        else:
            print("No covered blank changes found. Review other changes separately.")
    return 1 if output["findings"] else 0


if __name__ == "__main__":
    sys.exit(main())
