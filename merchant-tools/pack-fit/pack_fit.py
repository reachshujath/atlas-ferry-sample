"""Check a proposed mix against final pack size, product multiples and stock."""
import re


def fit(rows, size):
    if type(size)!=int or not 1<=size<=200:
        raise ValueError('Pack size must be 1 to 200')
    if not isinstance(rows,list) or not 1<=len(rows)<=30:
        raise ValueError('Supply 1 to 30 products')
    names=[]
    # For each subtotal keep total ways, best edit score, number tied and one witness.
    states={0:(1,(0,0),1,())}
    current=0
    issues={}
    for row in rows:
        if not isinstance(row,(list,tuple)) or len(row)!=6:
            raise ValueError('Expected SKU, proposed, stock, minimum, maximum, multiple')
        sku,want,stock,low,high,step=row
        if not isinstance(sku,str) or not re.fullmatch('[A-Za-z0-9_.-]{1,48}',sku) or sku in names:
            raise ValueError('Use distinct simple SKU codes')
        if (any(type(n)!=int or not 0<=n<=10000 for n in row[1:])
                or not 1<=low<=high or not step or want>200):
            raise ValueError('Check integer quantities and positive limits')
        current+=want
        names.append(sku)
        problems=[]
        if want>stock: problems.append('stock')
        if want and want<low: problems.append('minimum')
        if want>high: problems.append('maximum')
        if want%step: problems.append('multiple')
        if problems: issues[sku]=problems
        choices=[0]+list(range(((low+step-1)//step)*step,min(stock,high,size)+1,step))
        new={}
        for subtotal,(ways,score,ties,witness) in states.items():
            for q in choices:
                total=subtotal+q
                if total>size: break
                cost=(score[0]+abs(q-want),score[1]+int(q!=want))
                prev=new.get(total)
                count=ways+(prev[0] if prev else 0)
                if not prev or cost<prev[1]:
                    new[total]=(count,cost,ties,witness+(q,))
                else:
                    new[total]=(count,prev[1],prev[2]+(ties if cost==prev[1] else 0),prev[3])
        states=new
    result=dict(reachable_sizes=sorted(t for t in states if t),target=size,proposed_total=current,issues=issues,
                largest_reachable_at_most_target=max(states),ways=0,best_count=0,
                solution=None,unit_edits=None,lines_changed=None,status='impossible')
    if size in states:
        ways,score,ties,witness=states[size]
        result.update(ways=ways,best_count=ties,solution=dict(zip(names,witness)),
                      unit_edits=score[0],lines_changed=score[1],
                      status='valid' if not score[0] else 'adjust')
    return result


def review(rows, size):
    r=fit(rows,size)
    r['changes']=[]
    r['stock_total']=sum(row[2] for row in rows)
    r['cause']=None
    if r['solution'] is None:
        if r['stock_total']<size:
            r['cause']='stock_below_target'
        else:
            relaxed=[(sku,q,size,lo,hi,m) for sku,q,stock,lo,hi,m in rows]
            r['cause']='stock_distribution' if fit(relaxed,size)['ways'] else 'rules_block_target'
    else:
        for sku,q,*_ in rows:
            after=r['solution'][sku]
            if after!=q:
                r['changes'].append(dict(sku=sku,before=q,after=after,delta=after-q))
    for field in ('ways','best_count'):
        r[field]=str(r[field])
    return r


def read_mix(path):
    import csv
    import io
    with open(path,'rb') as source:
        data=source.read(16385)
    if len(data)>16384 or b'\0' in data:
        raise ValueError('Use a UTF-8 CSV up to 16384 bytes without nulls')
    reader=csv.reader(io.StringIO(data.decode('utf-8-sig'),newline=''),strict=True)
    if next(reader,None)!=['sku','proposed','stock','minimum','maximum','multiple']:
        raise ValueError('Expected sku,proposed,stock,minimum,maximum,multiple')
    rows=[]
    for line in reader:
        if len(rows)>=30:
            raise ValueError('Use at most 30 products')
        if len(line)!=6 or not all(re.fullmatch('0|[1-9][0-9]{0,4}',x) for x in line[1:]):
            raise ValueError(f'Check columns and whole numbers near line {reader.line_num}')
        rows.append((line[0],*map(int,line[1:])))
    return rows


def describe(r):
    yield f"Pack Fit | {r['status']} | proposed {r['proposed_total']} | target {r['target']}"
    for sku,issues in r['issues'].items():
        yield f"Check {sku}: "+', '.join(issues)
    yield f"Exact mixes: {r['ways']}"
    if r['cause']:
        yield {'stock_below_target':'Total stock is below the target. Other limits may also apply.',
               'stock_distribution':'Enough units overall, but the available counts by SKU block this size. More stock of the right SKU(s) could help.',
               'rules_block_target':'Even unlimited stock cannot meet this size with these quantity rules.'}[r['cause']]
        yield 'Reachable smaller sizes: '+(', '.join(map(str,r['reachable_sizes'])) or 'none')
        return
    yield f"Unit edits: {r['unit_edits']} | changed lines: {r['lines_changed']} | equally good mixes: {r['best_count']}"
    for item in r['changes']:
        yield f"  {item['sku']}: {item['before']} -> {item['after']} ({item['delta']:+d})"
    yield 'One exact mix: '+', '.join(f'{sku} x {q}' for sku,q in r['solution'].items() if q)


def main():
    import argparse
    import csv
    import json
    parser=argparse.ArgumentParser(description='Check one fixed-size assortment against quantity rules.')
    parser.add_argument('file',help='UTF-8 CSV of products')
    parser.add_argument('--size',type=int,required=True)
    parser.add_argument('--json',action='store_true')
    args=parser.parse_args()
    try:
        r=review(read_mix(args.file),args.size)
    except (OSError,ValueError,csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(r,indent=2) if args.json else '\n'.join(describe(r)))


if __name__=='__main__':
    main()
