"""Exact weight-only packing for a small order of indivisible units."""


def plan(weights, limit, tare=0, shipment=None):
    def positive(n):
        return type(n) is int and 1<=n<=10000000
    if not positive(limit) or type(tare) is not int or not 0<=tare<limit:
        raise ValueError('Check gross parcel limit and packaging grams')
    if shipment is not None and not positive(shipment):
        raise ValueError('Check gross shipment limit')
    if not isinstance(weights,list) or not 1<=len(weights)<=16 or not all(map(positive,weights)):
        raise ValueError('Use 1 to 16 positive whole gram weights up to 10000000 each')
    cap=limit-tare
    blocked=[i for i,w in enumerate(weights) if w>cap]
    answer=dict(payload_limit=cap,overweight_indices=blocked,goods=sum(weights),
                weight_lower_bound=(sum(weights)+cap-1)//cap,
                minimum_parcels=None,parcels=[],gross=None,shipment_excess=None)
    if blocked:
        return dict(answer,status='overweight_unit')
    # For each subset, minimize parcel count then weight of the last open parcel.
    # A lighter open parcel can accept any next item a heavier one could accept.
    size=1<<len(weights)
    scores=[(0,0)]*size
    last=[None]*size
    for mask in range(1,size):
        left=mask
        best=(len(weights)+1,0)
        while left:
            bit=left & -left
            left^=bit
            i=bit.bit_length()-1
            boxes,used=scores[mask^bit]
            w=weights[i]
            score=(boxes+1,w) if not boxes or used+w>cap else (boxes,used+w)
            if score<best:
                best=score
                last[mask]=i
        scores[mask]=best
    order=[]
    mask=size-1
    while mask:
        i=last[mask]
        order.append(i)
        mask^=1<<i
    parcels=[]
    for i in reversed(order):
        if not parcels or parcels[-1]['remaining']<weights[i]:
            parcels.append(dict(indices=[],gross=tare,remaining=cap))
        p=parcels[-1]
        p['indices'].append(i)
        p['gross']+=weights[i]
        p['remaining']-=weights[i]
    gross=sum(p['gross'] for p in parcels)
    excess=None if shipment is None else max(0,gross-shipment)
    return dict(answer,status='shipment_exceeded' if excess else 'packed',
                minimum_parcels=len(parcels),parcels=parcels,gross=gross,shipment_excess=excess)


def read_order(path):
    import csv, io, re
    with open(path,'rb') as source:
        data=source.read(8193)
    if len(data)>8192 or b'\0' in data:
        raise ValueError('Use a UTF-8 CSV up to 8192 bytes without null bytes')
    rows=csv.reader(io.StringIO(data.decode('utf-8-sig'),newline=''),strict=True)
    if next(rows,None)!=['sku','quantity','unit_g']:
        raise ValueError('Expected sku,quantity,unit_g')
    codes=[]
    weights=[]
    for n,row in enumerate(rows,2):
        if len(row)!=3 or not re.fullmatch('[A-Za-z0-9_.-]{1,48}',row[0]) or row[0] in codes:
            raise ValueError(f'Record {n} needs three columns and a unique simple SKU')
        if not all(re.fullmatch('[1-9][0-9]{0,7}',s) for s in row[1:]):
            raise ValueError(f'Check positive whole numbers at record {n}')
        sku,q,w=row[0],int(row[1]),int(row[2])
        if q+len(codes)>16 or w>10000000:
            raise ValueError(f'Record {n} exceeds the order size or weight bounds')
        codes.extend([sku]*q)
        weights.extend([w]*q)
    return codes,weights


def report(path,limit,tare,shipment):
    from collections import Counter
    codes,weights=read_order(path)
    r=plan(weights,limit,tare,shipment)
    r.update(parcel_limit=limit,tare=tare,shipment_limit=shipment,units=len(weights),
             unit_weights=dict(zip(codes,weights)),unit_counts=dict(Counter(codes)))
    r['overweight']={codes[i]:weights[i]-r['payload_limit'] for i in r.pop('overweight_indices')}
    for p in r['parcels']:
        p['items']=dict(Counter(codes[i] for i in p.pop('indices')))
    return r


def summary(r):
    yield f"{r['units']} units | {r['goods']} g goods | {r['parcel_limit']} g parcel limit"
    yield f"{r['tare']} g packaging per parcel | {r['payload_limit']} g usable per parcel"
    if r['overweight']:
        yield 'STOP - no complete plan. Shipment total unchecked.'
        for sku,over in r['overweight'].items():
            yield f"{sku} ({r['unit_counts'][sku]} units): each exceeds payload by {over} g"
        return
    yield f"Weight lower bound: {r['weight_lower_bound']} | Minimum whole parcels: {r['minimum_parcels']}"
    if r['shipment_limit'] is None:
        yield f"{r['gross']} g packed | Shipment limit unchecked"
    elif r['shipment_excess']:
        yield f"STOP - {r['gross']} g exceeds shipment limit {r['shipment_limit']} g by {r['shipment_excess']} g. Diagnostic layout only."
    else:
        yield f"{r['gross']} g packed | Within shipment limit {r['shipment_limit']} g by {r['shipment_limit']-r['gross']} g"


def cards(r):
    for i,p in enumerate(r['parcels'],1):
        title=f"Parcel {i} of {r['minimum_parcels']} | {p['gross']} g gross | {p['remaining']} g spare"
        rows=[f"{q} x {sku} ({r['unit_weights'][sku]} g each)" for sku,q in p['items'].items()]
        yield title,rows


def sheet(r):
    from html import escape
    yield """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Parcel Count</title>
<style>
body{font:16px/1.45 system-ui;color:#183247;margin:2em auto;padding:0 1em;max-width:48rem}
h1{margin:0;letter-spacing:-.04em}header{border-top:5px solid #146759}
p{margin:.35em 0}strong{color:#9f2e19}article{break-inside:avoid;border:1px solid #81959a;border-radius:8px;padding:1em;margin:1em 0;overflow-wrap:anywhere}
h2{margin:0 0 .6em;font-size:1.1em;color:#146759}small{display:block;margin-top:1em}
@media print{body{font-size:11pt;margin:0;padding:0}}
</style><header><h1>Parcel Count</h1><p>Weight only &middot; Check dimensions, carrier rules and actual weights separately.</p>"""
    for line in summary(r):
        tag='strong' if line.startswith('STOP') else 'span'
        yield f'<p><{tag}>{escape(line)}</{tag}></p>'
    yield '</header>'
    for title,rows in cards(r):
        yield f'<article><h2>{escape(title)}</h2>'
        if r['shipment_excess']:
            yield '<strong>Shipment overweight &middot; Diagnostic only</strong>'
        elif r['shipment_limit'] is None:
            yield '<p>Shipment limit unchecked</p>'
        for row in rows:
            yield '<p>&#9744; '+escape(row)+'</p>'
        yield '<small>Measured gross __________ g &nbsp; Checked by __________</small></article>'
    yield '</html>'


def main():
    import argparse,csv,json
    ap=argparse.ArgumentParser(description='Minimize identical parcels by weight only. Use whole grams.')
    ap.add_argument('file')
    ap.add_argument('--limit',type=int,required=True,help='gross limit per parcel')
    ap.add_argument('--tare',type=int,required=True,help='packaging per parcel')
    ap.add_argument('--shipment',type=int,help='optional gross limit for all parcels combined')
    formats=ap.add_mutually_exclusive_group()
    formats.add_argument('--json',action='store_true')
    formats.add_argument('--sheet',help='new .html file for printing')
    args=ap.parse_args()
    try:
        r=report(args.file,args.limit,args.tare,args.shipment)
        if args.sheet:
            if not args.sheet.lower().endswith('.html'):
                raise ValueError('Use a new .html filename')
            with open(args.sheet,'x',encoding='utf-8') as out:
                out.write('\n'.join(sheet(r)))
        if args.json:
            print(json.dumps(r,indent=2))
        else:
            print(*summary(r),sep='\n')
            for title,rows in cards(r):
                print(title)
                for line in rows:
                    print('  '+line)
    except (OSError,ValueError,csv.Error) as exc:
        ap.error(str(exc))


if __name__=='__main__':
    main()
