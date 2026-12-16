"""Partition explicit Tiled world rectangle edges into neighbour intervals."""
from collections import defaultdict
from itertools import combinations


def edges(maps):
    if not isinstance(maps,list) or not 1<=len(maps)<=200:
        raise ValueError('Expected 1 to 200 explicit map rectangles')
    rect={}
    for item in maps:
        if not isinstance(item,dict):
            raise ValueError('Expected map objects')
        name=item.get('fileName')
        if (not isinstance(name,str) or not 1<=len(name)<=240 or not name.isprintable()
                or not name.strip() or name in rect):
            raise ValueError('Expected distinct printable map names')
        x,y,w,h=(item.get(k) for k in ('x','y','width','height'))
        if not all(type(v)==int and abs(v)<=10**9 for v in (x,y,w,h)) or min(w,h)<1:
            raise ValueError('Expected integer x,y and positive width,height in pixels')
        rect[name]=(x,y,x+w,y+h)
    touching=defaultdict(list)
    overlaps=[]
    for a,b in combinations(sorted(rect),2):
        x,y,r,s=rect[a]
        u,v,t,z=rect[b]
        l,h=max(x,u),min(r,t)
        top,bottom=max(y,v),min(s,z)
        if l<h and top<bottom:
            overlaps.append(dict(maps=[a,b],x=l,y=top,width=h-l,height=bottom-top))
        elif l<h and (s==v or z==y):
            north,south=(a,b) if s==v else (b,a)
            touching[north,'south'].append((l,h,south))
            touching[south,'north'].append((l,h,north))
        elif top<bottom and (r==u or t==x):
            west,east=(a,b) if r==u else (b,a)
            touching[west,'east'].append((top,bottom,east))
            touching[east,'west'].append((top,bottom,west))
    result=[]
    for name,(x,y,r,s) in sorted(rect.items()):
        for side,start,end in [('north',x,r),('east',y,s),('south',x,r),('west',y,s)]:
            spans=touching[name,side]
            cuts=sorted({start,end}|{p for l,h,_ in spans for p in (l,h)})
            for lo,hi in zip(cuts,cuts[1:]):
                others=sorted(peer for left,right,peer in spans if left<=lo<right)
                result.append(dict(map=name,side=side,start=lo,end=hi,
                              local_start=lo-start,local_end=hi-start,neighbors=others,
                              kind='open' if not others else 'shared' if len(others)==1 else 'multiple'))
    return dict(edges=result,overlaps=overlaps)


def unique_keys(pairs):
    obj={}
    for k,v in pairs:
        if k in obj:
            raise ValueError('Repeated JSON key')
        obj[k]=v
    return obj


def reject_number(_):
    raise ValueError('Nonstandard JSON number')


def review(data, focus=None):
    import json
    if not isinstance(data,bytes) or len(data)>1000000:
        raise ValueError('Use a UTF-8 world file up to 1 MB')
    doc=json.loads(data.decode('utf-8-sig'),object_pairs_hook=unique_keys,
                   parse_constant=reject_number)
    if not isinstance(doc,dict) or doc.get('type','world')!='world':
        raise ValueError('Expected a world object')
    if doc.get('patterns',[])!=[]:
        raise ValueError('Patterns are unsupported. Supply explicit map rectangles.')
    maps=doc.get('maps')
    result=edges(maps)
    records={m['fileName']:m for m in maps}
    if focus is not None:
        if focus not in records:
            raise ValueError('Focus must match an exact fileName')
        result['edges']=[e for e in result['edges'] if e['map']==focus]
        result['overlaps']=[o for o in result['overlaps'] if focus in o['maps']]
    opposite={'north':'south','south':'north','east':'west','west':'east'}
    counts=dict(shared=0,open=0,multiple=0)
    if sum(len(e['neighbors']) for e in result['edges'])>30000:
        raise ValueError('Dense result. Use --focus to inspect one map.')
    for e in result['edges']:
        counts[e['kind']]+=1
        axis='x' if e['side'] in ('north','south') else 'y'
        e['axis']=axis
        e['peers']=[]
        for name in e.pop('neighbors'):
            origin=records[name][axis]
            e['peers'].append(dict(map=name,side=opposite[e['side']],
                                   local_start=e['start']-origin,local_end=e['end']-origin))
    result.update(world_maps=len(maps),focus=focus,span_counts=counts)
    return result


def describe(result):
    import json
    def label(span):
        return (f"{json.dumps(span['map'])} {span['side']} "
                f"[{span['local_start']},{span['local_end']})")
    yield f"World Edges | {result['world_maps']} maps in file | local pixels [start,end)"
    yield 'Directed spans: '+', '.join(f'{n} {k}' for k,n in result['span_counts'].items())
    yield f"Overlapping pairs: {len(result['overlaps'])}"
    for o in result['overlaps']:
        yield (f"Overlap {json.dumps(o['maps'])} at world ({o['x']},{o['y']}) "
               f"size {o['width']} x {o['height']}")
    for e in result['edges']:
        line=(f"{label(e)} | world {e['axis']} [{e['start']},{e['end']}) | {e['kind']}")
        if e['peers']:
            line+=' -> '+', '.join(label(p) for p in e['peers'])
        yield line


def main():
    import argparse, sys
    import json
    parser=argparse.ArgumentParser(description='Inspect explicit Tiled world rectangles offline.')
    parser.add_argument('world')
    parser.add_argument('--focus',help='exact fileName to inspect')
    parser.add_argument('--json',action='store_true')
    args=parser.parse_args()
    try:
        with open(args.world,'rb') as stream:
            report=review(stream.read(1000001),args.focus)
    except (OSError,ValueError,RecursionError) as exc:
        parser.error(str(exc))
    if args.json:
        json.dump(report,sys.stdout,indent=2)
        print()
    else:
        for line in describe(report):
            print(line)


if __name__=='__main__':
    main()
