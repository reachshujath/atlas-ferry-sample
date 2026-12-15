"""Shared Shelf | plan whole offers across shared inventory. AI-assisted."""
from collections import defaultdict
from fractions import Fraction


def ident(s):
    return isinstance(s,str) and 1<=len(s)<=64 and s.strip()==s and s.isprintable()


def valid(x, low):
    return type(x) is int and low<=x<=1000000


def plan(stock, recipes):
    """Stock tuples are (pool, physical, held). Recipe tuples are (offer, target, pool, units)."""
    if not 1<=len(stock)<=10000 or not 1<=len(recipes)<=50000:
        raise ValueError("Check stock and recipe counts")
    available = {}
    for p,n,h in stock:
        if not ident(p) or p in available or not valid(n,0) or not valid(h,0) or h>n:
            raise ValueError("Invalid pool, duplicate or excessive hold")
        available[p] = n-h
    targets = {}
    links = {}
    for name,target,p,units in recipes:
        if not ident(name) or not ident(p) or p not in available or not valid(target,1) or not valid(units,1):
            raise ValueError("Unknown pool or invalid offer, target or units")
        if (name,p) in links or targets.setdefault(name,target)!=target:
            raise ValueError("Duplicate offer/pool pair or conflicting target")
        links[name,p] = units

    def use(q):
        totals = defaultdict(int)
        for (name,p),units in links.items():
            totals[p] += units*q[name]
        return totals

    # An optimal minimum fraction is k/t for some target t. Distinct such
    # fractions differ by >= 1/max_target**2. A finer grid isolates the optimum.
    scale = 2*max(targets.values())**2
    def required(point):
        return {name:(t*point+scale-1)//scale for name,t in targets.items()}
    lo,hi = 0,scale+1
    while lo+1<hi:
        mid = (lo+hi)//2
        if all(n<=available[p] for p,n in use(required(mid)).items()):
            lo = mid
        else:
            hi = mid
    minimum = required(lo)
    ratio = min(Fraction(minimum[k],t) for k,t in targets.items())
    current,full = use(minimum),use(targets)
    # For a strictly better minimum, each offer must exceed that exact ratio.
    higher = use({k:(ratio.numerator*t)//ratio.denominator+1 for k,t in targets.items()})
    pools = {p:dict(available=a,planned=current[p],left=a-current[p],
                    full_shortfall=max(0,full[p]-a),
                    extra_to_improve=None if ratio==1 else max(0,higher[p]-a))
             for p,a in available.items()}
    return dict(fraction=str(ratio),quantities=minimum,pools=pools)


def read_rows(path, header, numeric, limit):
    import csv
    import io
    import re
    from pathlib import Path
    file = Path(path)
    if not file.is_file():
        raise ValueError("Expected a regular CSV file")
    with file.open("rb") as stream:
        data = stream.read(8000001)
    if len(data) > 8000000:
        raise ValueError("CSV exceeds 8 MB")
    reader = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    if next(reader, None) != header.split(","):
        raise ValueError("Expected header: " + header)
    rows = []
    for line, row in enumerate(reader, 2):
        if len(rows) >= limit:
            raise ValueError(f"More than {limit} data rows")
        if len(row) != len(header.split(",")):
            raise ValueError(f"Wrong field count in record {line}")
        for i in numeric:
            if not re.fullmatch("[0-9]{1,7}", row[i]):
                raise ValueError(f"Expected whole number in record {line}, column {i+1}")
            row[i] = int(row[i])
        rows.append(row)
    return rows


def main():
    import argparse
    import csv
    import json
    import sys
    parser = argparse.ArgumentParser(description="Plan whole packs from shared stock. Offline, read only.")
    parser.add_argument("files", nargs="*", metavar="CSV", help="stock.csv then offers.csv")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.demo and not args.files:
        stock = [("tea",14,2), ("tin",3,0)]
        offers = [("twin",4,"tea",2), ("triple",4,"tea",3), ("triple",4,"tin",1)]
    elif not args.demo and len(args.files)==2:
        try:
            stock = read_rows(args.files[0], "pool,physical,held", [1,2], 10000)
            offers = read_rows(args.files[1], "offer,target,pool,units", [1,3], 50000)
        except (ValueError, OSError, csv.Error) as e:
            parser.error(str(e))
    else:
        parser.error("Use --demo alone or supply stock.csv and offers.csv")
    try:
        result = plan(stock, offers)
    except ValueError as e:
        parser.error(str(e))
    result["targets"] = {name:t for name,t,_,_ in offers}
    result["warning"] = ("Cannot make one of every offer together. Review the mix. "
                         "Some offers may still be possible." if result["fraction"]=="0" else None)
    if args.json:
        print(json.dumps(result, indent=2))
        return
    sys.stdout.reconfigure(errors="backslashreplace")
    print("Best minimum share of target:",result["fraction"])
    if result["warning"]:
        print("WARNING:",result["warning"])
    for name,n in result["quantities"].items():
        print(f"Offer {name!r}: {n} of {result['targets'][name]} packs")
    for p,row in result["pools"].items():
        print(f"Pool {p!r}:", "  ".join(f"{k}={v if v is not None else 'n/a'}" for k,v in row.items()))
    print("To raise the minimum, add all extra_to_improve amounts together across their respective pools.")


if __name__ == "__main__":
    main()
