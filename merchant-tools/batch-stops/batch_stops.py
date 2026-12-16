"""Group whole orders by shelf overlap within cart slots and unit capacity."""
from functools import lru_cache
import re


def solve(orders,slots,capacity):
    def code(v):
        return isinstance(v,str) and re.fullmatch(r'[A-Za-z0-9_.-]{1,32}',v)
    if not isinstance(orders,list) or not 1<=len(orders)<=12:
        raise ValueError('Supply 1 to 12 orders')
    if type(slots)!=int or not 1<=slots<=12 or type(capacity)!=int or not 1<=capacity<=10000:
        raise ValueError('Use 1 to 12 slots and 1 to 10000 units')
    names=[]
    for row in orders:
        if not isinstance(row,(tuple,list)) or len(row)!=2:
            raise ValueError('Expected order code and shelf counts')
        name,counts=row
        if not code(name) or name in names or not isinstance(counts,dict) or not 1<=len(counts)<=32:
            raise ValueError('Use distinct order codes and 1 to 32 shelves per order')
        if any(not code(k) or type(v)!=int or not 1<=v<=10000 for k,v in counts.items()):
            raise ValueError('Check shelf codes and positive unit counts')
        names.append(name)
    qty=[sum(d.values()) for _,d in orders]
    blocked=[name for name,n in zip(names,qty) if n>capacity]
    if blocked:
        return dict(status='order_exceeds_cart',blocked=blocked)
    n=len(orders)
    units=[0]*(1<<n)
    stops=[0]*(1<<n)
    shelves={s:i for i,s in enumerate(sorted({s for _,d in orders for s in d}))}
    masks=[sum(1<<shelves[s] for s in d) for _,d in orders]
    for subset in range(1,1<<n):
        bit=subset & -subset
        i=bit.bit_length()-1
        units[subset]=units[subset^bit]+qty[i]
        stops[subset]=stops[subset^bit]|masks[i]

    @lru_cache(None)
    def best(left,by_stops):
        if not left:
            return (0,0),1,()
        # Fix the earliest remaining order to avoid counting round permutations.
        anchor=left & -left
        free=left^anchor
        sub=free
        score=None
        while True:
            group=sub|anchor
            if group.bit_count()<=slots and units[group]<=capacity:
                (rounds,visits),ways,tail=best(left^group,by_stops)
                cost=(rounds+1,visits+stops[group].bit_count())
                if score is None or (cost[::-1]<score[::-1] if by_stops else cost<score):
                    score=cost
                    count=ways
                    result=(group,)+tail
                elif score==cost:
                    count+=ways
            if not sub:break
            sub=(sub-1)&free
        return score,count,result

    def describe(groups):
        batches=[]
        for m in groups:
            ids=[name for i,name in enumerate(names) if m>>i&1]
            batches.append(dict(orders=ids,units=units[m],stops=stops[m].bit_count()))
        return dict(rounds=len(groups),visits=sum(x['stops'] for x in batches),batches=batches)

    queue=[]
    group=0
    for i,q in enumerate(qty):
        if group.bit_count()==slots or units[group]+q>capacity:
            queue.append(group)
            group=0
        group|=1<<i
    queue.append(group)
    _,ties,solution=best((1<<n)-1,False)
    _,other_ties,alternative=best((1<<n)-1,True)
    baseline=describe(queue)
    def compare(groups):
        data=describe(groups)
        for k in ('rounds','visits'):
            data[k+'_delta']=data[k]-baseline[k]
        return data
    return dict(status='planned',original=baseline,optimal=compare(solution),ties=ties,
                visits_first=compare(alternative),visits_first_ties=other_ties)


def read_orders(path):
    import csv,io
    with open(path,'rb') as f:
        raw=f.read(32769)
    if len(raw)>32768 or b'\0' in raw:
        raise ValueError('Use a UTF-8 CSV up to 32768 bytes without nulls')
    rows=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True)
    if next(rows,None)!=['order','shelf','units']:
        raise ValueError('Expected order,shelf,units')
    orders={}
    for n,row in enumerate(rows,2):
        if len(row)!=3 or not re.fullmatch('[1-9][0-9]{0,4}',row[2]):
            raise ValueError(f'Check column count and positive whole units at record {n}')
        name,shelf,q=row
        counts=orders.setdefault(name,{})
        if shelf in counts:
            raise ValueError(f'Combine duplicate order and shelf at record {n}')
        if len(orders)>12 or len(counts)>=32:
            raise ValueError('Use at most 12 orders and 32 shelves per order')
        counts[shelf]=int(q)
    return list(orders.items())


def report(path,slots,capacity):
    orders=read_orders(path)
    r=solve(orders,slots,capacity)
    r.update(slots=slots,capacity=capacity,order_count=len(orders))
    if r['status']!='planned':
        r['excess_units']={k:sum(d.values())-capacity for k,d in orders if k in r['blocked']}
    else:
        r['tradeoff']=r['optimal']['visits']!=r['visits_first']['visits']
    return r


def describe(r):
    yield f"Batch Stops | Orders {r['order_count']} | Slots {r['slots']} | Unit limit {r['capacity']}"
    if r['status']!='planned':
        yield "No whole-order plan. Orders over capacity:"
        for k,v in r['excess_units'].items():
            yield f"  {k} by {v} unit{'' if v==1 else 's'}"
        return
    for k,label,tie in [('original','Queue',None),('optimal','Rounds first','ties'),
                        ('visits_first','Shelf visits first','visits_first_ties')]:
        b=r[k]
        yield f"\n{label}: Rounds {b['rounds']} | Shelf visits {b['visits']}"
        if tie:
            yield f"  Change vs queue: rounds {b['rounds_delta']:+d}, visits {b['visits_delta']:+d} | Optimal groupings: {r[tie]}"
        for i,row in enumerate(b['batches'],1):
            yield f"  {i}. {', '.join(row['orders'])} | Units {row['units']} | Stops {row['stops']}"
    if r['tradeoff']:
        yield '\nTradeoff: fewer rounds require more shelf visits than the visits-first plan.'
    yield 'One visit per distinct shelf per round. No distance or time estimate.'


if __name__=='__main__':
    import argparse,csv,json
    ap=argparse.ArgumentParser(description='Compare whole-order picking rounds and shelf visits.')
    ap.add_argument('file')
    ap.add_argument('--slots',required=True,type=int,help='maximum orders per round')
    ap.add_argument('--capacity',required=True,type=int,help='maximum total units per round')
    ap.add_argument('--json',action='store_true')
    args=ap.parse_args()
    try:
        r=report(args.file,args.slots,args.capacity)
    except (ValueError,OSError,csv.Error) as exc:
        ap.error(str(exc))
    print(json.dumps(r,indent=2) if args.json else '\n'.join(describe(r)))
