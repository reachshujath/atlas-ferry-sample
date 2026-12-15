"""Zone Order 1.0 | Compare ordered numeric postcode rules offline. AI-assisted."""
import argparse
import csv
import io
import json
from pathlib import Path
import re
from heapq import heappush,heappop


def interval(expr,width):
    if type(width)!=int or not 1<=width<=8 or not isinstance(expr,str):
        raise ValueError('Check rule and width')
    if expr=='*':
        return 0,10**width
    if re.fullmatch(r'[0-9]+[*]',expr) and len(expr)-1<width:
        step=10**(width-len(expr)+1)
        lo=int(expr[:-1])*step
        return lo,lo+step
    parts=expr.replace('…','...').split('...')
    if len(parts) not in (1,2) or any(len(p)!=width or not re.fullmatch('[0-9]+',p) for p in parts):
        raise ValueError('Use fixed digits, prefix* or first...last')
    a,b=int(parts[0]),int(parts[-1])
    if a>b:
        raise ValueError('Reversed range')
    return a,b+1


def segments(rows,width):
    if type(width)!=int or not 1<=width<=8 or not 1<=len(rows)<=20000:
        raise ValueError('Use 1-8 digits and 1-20000 rules')
    events={0:[],10**width:[]}
    zones=set()
    previous=None
    for i,(zone,expr) in enumerate(rows):
        if not isinstance(zone,str) or not re.fullmatch('[a-zA-Z0-9_-]{1,48}',zone):
            raise ValueError('Use a stable zone identifier')
        if zone!=previous and zone in zones:
            raise ValueError('Keep each zone together')
        zones.add(zone)
        previous=zone
        a,b=interval(expr,width)
        events.setdefault(a,[]).append((i,b,zone))
        events.setdefault(b,[])
    heap=[]
    winners={}
    for x in sorted(events):
        for event in events[x]:
            heappush(heap,event)
        while heap and heap[0][1]<=x:
            heappop(heap)
        winners[x]=heap[0][2] if heap else None
    return winners


def compare(old,new,width=6):
    before=segments(old,width)
    after=segments(new,width)
    cuts=sorted(before.keys()|after.keys())
    changes=[]
    a=b=None
    for x,y in zip(cuts,cuts[1:]):
        a,b=before.get(x,a),after.get(x,b)
        if a==b:
            continue
        if changes and changes[-1][1]==x and changes[-1][2:]==[a,b]:
            changes[-1][1]=y
        else:
            changes.append([x,y,a,b])
    fmt=lambda x:str(x).zfill(width)
    return [dict(first=fmt(x),last=fmt(y-1),before=a,after=b,count=y-x)
            for x,y,a,b in changes]


def read_rules(path, width):
    """A slice identifies one common country and state context."""
    source = Path(path)
    if not source.is_file():
        raise ValueError("Expected a local file")
    with source.open("rb") as f:
        raw = f.read(4000001)
    if len(raw) > 4000000:
        raise ValueError("File over 4 MB")
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    if next(reader, None) != ["context", "zone", "rule"]:
        raise ValueError("First row must be context,zone,rule")
    context = None
    rows = []
    for row in reader:
        if not row:
            continue
        if len(rows) >= 20000:
            raise ValueError("More than 20,000 rules")
        if len(row) != 3 or not re.fullmatch("[a-zA-Z0-9_-]{1,48}", row[0]):
            raise ValueError(f"Line {reader.line_num} needs a context, zone and rule")
        scope, zone, rule = row
        if context is not None and scope != context:
            raise ValueError(f"Mixed contexts at line {reader.line_num}")
        context = scope
        try:
            interval(rule, width)
        except ValueError as error:
            raise ValueError(f"Line {reader.line_num} | {error}") from None
        rows.append((zone, rule))
    if not rows:
        raise ValueError("Expected at least one rule")
    return context, rows


def report(old, new, context, width):
    changes = compare(old, new, width)
    totals = {}
    for r in changes:
        key = (r["before"], r["after"])
        totals[key] = totals.get(key, 0) + r["count"]
        lo, hi = int(r["first"]), int(r["last"])
        r["probe_strings"] = [str(i).zfill(width) for i in sorted({lo-1,lo,hi,hi+1})
                              if 0 <= i < 10**width]
    return dict(context=context, width=width, changed_strings=sum(totals.values()),
                transitions=[dict(before=a, after=b, count=n) for (a,b),n in totals.items()],
                intervals=changes)


def show(data):
    print(f"{data['context']} | {data['width']} digits | {data['changed_strings']:,} changed strings")
    print("Counts include unassigned codes. Check real test addresses separately.")
    if not data["intervals"]:
        print("Same first matches across all supplied rules.")
        return
    def label(row):
        return (row["before"] or "[unmatched]") + " -> " + (row["after"] or "[unmatched]")
    print("\nFIRST MATCH BY TRANSITION")
    for row in data["transitions"]:
        print(f"{label(row)}   {row['count']:,}")
    print("\nINCLUSIVE INTERVALS | FIRST MATCH | EDGE STRINGS TO CHECK")
    for row in data["intervals"]:
        print(row["first"] + ".." + row["last"], label(row), " ".join(row["probe_strings"]), sep=" | ")


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("files", nargs="*", metavar="CSV", help="before.csv after.csv in that order")
    cli.add_argument("--width", type=int, help="fixed number of digits (1 to 8, default 6)")
    cli.add_argument("--json", action="store_true", help="emit machine-readable output")
    cli.add_argument("--demo", action="store_true", help="try a six-digit priority change")
    args = cli.parse_args()
    width = 6 if args.width is None else args.width
    if not 1 <= width <= 8:
        cli.error("Width must be 1 to 8")
    try:
        if args.demo:
            if args.files or args.width is not None:
                cli.error("Use --demo alone or with --json")
            context = "demo"
            old = [("metro", "500*"), ("local", "500950...501049"), ("other", "*")]
            new = [old[1], old[0], old[2]]
        else:
            if len(args.files) != 2:
                cli.error("Supply before.csv after.csv or use --demo")
            context, old = read_rules(args.files[0], width)
            proposed, new = read_rules(args.files[1], width)
            if context != proposed:
                cli.error("Contexts must match between files")
        result = report(old, new, context, width)
    except (ValueError, OSError, csv.Error) as error:
        cli.error(str(error))
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        show(result)


if __name__ == "__main__":
    main()
