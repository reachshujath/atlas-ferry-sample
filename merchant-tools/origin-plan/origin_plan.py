"""Minimum dispatch locations for one divisible order with uncertain stock."""
from itertools import combinations
import re


def plan(locations, rows):
    def code(v):
        return isinstance(v,str) and re.fullmatch(r'[A-Za-z0-9_.-]{1,48}',v)
    if (not isinstance(locations,list) or not 1<=len(locations)<=12 or
            not all(map(code,locations)) or len(set(locations))!=len(locations)):
        raise ValueError('Supply 1 to 12 unique eligible location codes')
    if not isinstance(rows,list) or not 1<=len(rows)<=100:
        raise ValueError('Supply 1 to 100 order lines')
    n=len(locations)
    seen=set()
    missing=[]
    for row in rows:
        if not isinstance(row,(list,tuple)) or len(row)!=2+n:
            raise ValueError('Expected sku, demand and one count per location')
        sku,need,*stock=row
        if not code(sku) or sku in seen or type(need)!=int or not 1<=need<=1000000:
            raise ValueError('Invalid or repeated SKU or invalid demand')
        seen.add(sku)
        for i,x in enumerate(stock):
            if x is None:
                missing.append((sku,locations[i]))
            elif type(x)!=int or not 0<=x<=1000000:
                raise ValueError('Invalid stock quantity')

    def solve(optimistic):
        req=[(need,[x if x is not None else (need if optimistic else 0)
                    for x in stock]) for _,need,*stock in rows]
        if any(sum(stock)<need for need,stock in req):
            return None
        for k in range(1,n+1):
            options=[idx for idx in combinations(range(n),k)
                     if all(sum(stock[i] for i in idx)>=need for need,stock in req)]
            if options:
                chosen=options[0]
                allocation={}
                verify=[]
                for sku,need,*stock in rows:
                    picked={}
                    # Use confirmed stock before any hypothetical quantities.
                    for i in sorted(chosen,key=lambda j:stock[j] is None):
                        take=min(need,stock[i]) if stock[i] is not None else (need if optimistic else 0)
                        if take:
                            picked[locations[i]]=take
                            if stock[i] is None:
                                verify.append((sku,locations[i],take))
                            need-=take
                    assert need==0
                    allocation[sku]=picked
                return dict(count=k,choices=len(options),sites=[locations[i] for i in chosen],
                            allocation=allocation,verify=verify)
    known=solve(False)
    best=solve(True) if missing else known
    gaps={sku:need-sum(stock) for sku,need,*stock in rows
          if None not in stock and sum(stock)<need}
    status=('short' if not best else 'unconfirmed' if not known else
            'could_reduce' if best['count']<known['count'] else 'minimum_proven')
    return dict(status=status,confirmed=known,optimistic=best,missing=missing,shortages=gaps)


def inspect_order(locations, rows):
    result = plan(locations, rows)
    sites = {}
    for i, site in enumerate(locations):
        gaps, unknown = {}, {}
        for sku, demand, *stock in rows:
            if stock[i] is None:
                unknown[sku] = demand
            elif stock[i] < demand:
                gaps[sku] = demand - stock[i]
        sites[site] = dict(status='blocked' if gaps else 'check' if unknown else 'fits',
                           deficits=gaps, minimum_to_verify=unknown)
    result['single_site'] = sites
    return result


def read_order(path):
    import csv
    import io
    with open(path, 'rb') as stream:
        raw = stream.read(100001)
    if len(raw)>100000 or b'\0' in raw:
        raise ValueError('Use a UTF-8 CSV up to 100000 bytes without NUL characters')
    source = csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    header = next(source, [])
    if not 3<=len(header)<=14 or header[:2]!=['sku','demand'] or len(set(header))!=len(header):
        raise ValueError('Expected sku,demand and 1 to 12 distinct location columns')
    rows = []
    for row in source:
        if len(row)!=len(header) or len(rows)>=100:
            raise ValueError(f'Check column count and 100-line limit near line {source.line_num}')
        values = []
        for col, cell in enumerate(row[1:], 1):
            if col>1 and cell=='?':
                values.append(None)
            elif re.fullmatch(r'0|[1-9][0-9]{0,6}', cell):
                values.append(int(cell))
            else:
                raise ValueError(f'Use whole numbers or ? for unknown stock at line {source.line_num}, column {col+1}')
        rows.append([row[0], *values])
    return inspect_order(header[2:], rows)


def describe(r):
    def pairs(d):
        return ', '.join(f'{k} x {v}' for k,v in d.items())
    yield 'Origin Plan | ' + {
        'minimum_proven':'Minimum location count proven for these inputs',
        'could_reduce':'A stock check could reduce the number of locations',
        'unconfirmed':'No complete allocation confirmed. Verify stock before planning.',
        'short':'Order cannot be covered. Known shortages: '+pairs(r['shortages'])
    }[r['status']]
    yield f"Unknown stock cells: {len(r['missing'])}"
    yield '\nCan one site cover the entire order?'
    for name, site in r['single_site'].items():
        fields = [name, site['status']]
        if site['deficits']:
            fields.append('short '+pairs(site['deficits']))
        if site['minimum_to_verify']:
            fields.append('verify at least '+pairs(site['minimum_to_verify']))
        yield ' | '.join(fields)
    confirmed = r['confirmed']
    if confirmed:
        yield f"\nConfirmed stock | {confirmed['count']} location(s) | {confirmed['choices']} minimum site set(s)"
        for sku, pick in confirmed['allocation'].items():
            yield f"  {sku} -> {pairs(pick)}"
    if r['status'] in ('could_reduce','unconfirmed'):
        best = r['optimistic']
        yield f"\nHypothetical only | {best['count']} location(s) | {', '.join(best['sites'])}"
        for sku, loc, qty in best['verify']:
            yield f"  Verify at least {qty} of {sku} at {loc}"
        yield 'Update the worksheet and rerun before relying on this option.'
    yield '\nCounts refer to locations. Check current availability and shipping rules separately.'


def main():
    import argparse
    import csv
    import json
    parser=argparse.ArgumentParser(description='Check dispatch locations for one order offline.')
    parser.add_argument('file', help='CSV with sku,demand and one column per location')
    parser.add_argument('--json',action='store_true',help='include both bounds and allocations')
    args=parser.parse_args()
    try:
        result=read_order(args.file)
    except (OSError,ValueError,csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(result,indent=2) if args.json else '\n'.join(describe(result)))


if __name__=='__main__':
    main()
