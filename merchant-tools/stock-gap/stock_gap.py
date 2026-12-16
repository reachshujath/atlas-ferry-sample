"""Model a single decrease in a managed stock pool under fixed thresholds."""


def check(before, drop, store, out, item=None, parent=None):
    """None is an explicitly absent override. '?' means unknown."""
    for v in (before,drop,store,out):
        if type(v) is not int or not 0<=v<=1000000:
            raise ValueError('Expected whole units from zero to one million')
    if drop==0:
        raise ValueError('Use a positive decrease')
    for v in (item,parent):
        if not (v is None or (isinstance(v,str) and v=='?') or
                (type(v) is int and 0<=v<=1000000)):
            raise ValueError('Check override values')
    after=before-drop
    source,low=next((name,v) for name,v in [('item',item),('parent',parent),('store',store)]
                    if v is not None)
    r=dict(before=before,drop=drop,after=after,threshold_source=source,low=low if low!='?' else None,
           out=out,first_out_drop=max(0,before-out),entry_drop_range=None,
           threshold_range_for_this_drop=[after,before-1] if after>out else None,
           warning_band_width=None,prior=None,final=None,event='unknown_threshold')
    if low=='?':
        return r

    def band(q):
        if q<=out:return 'out'
        if q<=low:return 'low'
        return 'above'

    prior,final=band(before),band(after)
    r.update(prior=prior,final=final,warning_band_width=max(0,low-out))
    if prior=='out':
        event='already_out'
    elif prior=='low':
        event='low_to_out' if final=='out' else 'already_low'
    elif final=='low':
        event='entered_low'
    elif final=='out':
        event='skipped_low' if low>out else 'no_low_band'
    else:
        event='still_above'
    if prior=='above' and low>out:
        r['entry_drop_range']=[before-low,before-out-1]
    r['event']=event
    return r


def number(s):
    import re
    if not re.fullmatch('0|[1-9][0-9]{0,6}',s) or int(s)>1000000:
        raise ValueError('Use whole units from 0 to 1000000 without leading zeros')
    return int(s)


def override(s):
    if s=='-': return None
    if s=='?': return '?'
    return number(s)


def review(path,store,out):
    import csv,io,re
    from collections import Counter
    with open(path,'rb') as f:
        raw=f.read(131073)
    if len(raw)>131072 or b'\0' in raw:
        raise ValueError('Use a UTF-8 CSV up to 128 KiB without null bytes')
    reader=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True)
    if next(reader,None)!=['scenario','before','drop','item_low','parent_low']:
        raise ValueError('Expected scenario,before,drop,item_low,parent_low')
    rows=[]
    seen=set()
    for n,row in enumerate(reader,2):
        if n>2001: raise ValueError('Use at most 2000 scenarios')
        if len(row)!=5 or not re.fullmatch('[A-Za-z0-9_.-]{1,48}',row[0]) or row[0] in seen:
            raise ValueError(f'Record {n} needs five columns and a unique simple scenario code')
        name,start,drop,item,parent=row
        seen.add(name)
        try:
            r=check(number(start),number(drop),store,out,override(item),override(parent))
        except ValueError as e:
            raise ValueError(f'Record {n}: {e}. Use - for absent and ? for unknown overrides.') from e
        rows.append(dict(scenario=name,item_low=item,parent_low=parent,**r))
    if not rows: raise ValueError('No scenarios')
    return dict(store_low=store,out=out,scenarios=len(rows),
                counts=dict(Counter(r['event'] for r in rows)),
                empty_bands=sum(r['warning_band_width']==0 for r in rows),results=rows)


def interval(pair):
    if pair is None:return 'none'
    return str(pair[0]) if pair[0]==pair[1] else f'{pair[0]} to {pair[1]}'


def describe(report):
    yield f"Stock Gap | Scenarios {report['scenarios']} | Store low {report['store_low']} | Out {report['out']}"
    yield 'Events: '+', '.join(f'{k} {v}' for k,v in sorted(report['counts'].items()))
    yield f"Known empty warning bands: {report['empty_bands']}"
    for r in report['results']:
        yield f"\n{r['scenario']} | {r['before']} - {r['drop']} = {r['after']} | {r['event']}"
        if r['low'] is None:
            yield f"  Check {r['threshold_source']} override. Entry drops unknown."
        else:
            yield f"  Low {r['low']} from {r['threshold_source']} | {r['prior']} -> {r['final']}"
            if not r['warning_band_width']:
                yield "  No low range. Low threshold is at or below out."
            yield '  Drops that enter low: '+interval(r['entry_drop_range'])
        yield f"  First drop reaching out: {r['first_out_drop']}"
        yield '  Hypothetical low thresholds for entry on this drop: '+interval(r['threshold_range_for_this_drop'])
    yield '\nSingle-step model only. No live inventory or notification checks.'


if __name__=='__main__':
    import argparse,csv,json
    ap=argparse.ArgumentParser(description='Model stock decreases against low and out thresholds.')
    ap.add_argument('file')
    ap.add_argument('--store-low',type=number,required=True)
    ap.add_argument('--out',type=number,required=True)
    ap.add_argument('--json',action='store_true')
    args=ap.parse_args()
    try:
        data=review(args.file,args.store_low,args.out)
    except (OSError,ValueError,csv.Error) as exc:
        ap.error(str(exc))
    print(json.dumps(data,indent=2) if args.json else '\n'.join(describe(data)))
