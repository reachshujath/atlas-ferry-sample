"""Find exact offsets between periodic, labelled animation timelines."""
import re
from math import gcd


def timeline(frames):
    if not isinstance(frames,list) or not 1<=len(frames)<=256:
        raise ValueError('Supply 1 to 256 frames per loop')
    changes=[]
    time=0
    for i,f in enumerate(frames):
        if not isinstance(f,(tuple,list)) or len(f)!=2:
            raise ValueError('Expected a phase name and milliseconds')
        name,d=f
        if not isinstance(name,str) or not re.fullmatch('[A-Za-z0-9_.-]{1,48}',name):
            raise ValueError('Use short phase codes')
        if type(d)!=int or not 1<=d<=1000000:
            raise ValueError('Use 1 to 1000000 milliseconds')
        if i==0 or name!=frames[i-1][0]:
            changes.append((time,name))
        time+=d
    if frames[-1][0]==frames[0][0]:
        changes.pop(0)
    runs=[(start,label,(changes[(i+1)%len(changes)][0]-start)%time)
          for i,(start,label) in enumerate(changes)]
    return time,runs


def at(frames,elapsed):
    for i,(name,d) in enumerate(frames):
        if elapsed<d:
            return dict(index=i,phase=name,into_ms=elapsed,remaining_ms=d-elapsed)
        elapsed-=d
    raise ValueError('Outside loop')


def match(reference,added,elapsed):
    if type(elapsed)!=int or not 0<=elapsed<=10**15:
        raise ValueError('Use a nonnegative whole millisecond clock up to 10^15')
    p,a=timeline(reference)
    q,b=timeline(added)
    result=dict(reference_ms=p,added_ms=q,reference_now=at(reference,elapsed%p),
                offsets_ms=[],any_offset=False,seek_ms=None,added_now=None)
    if not a and not b and reference[0][0]==added[0][0]:
        result['any_offset']=True
        seek=0
    elif a and b:
        # A full joint cycle must contain the same number of transitions.
        if len(a)*q!=len(b)*p:
            return result
        steps=len(a)*len(b)//gcd(len(a),len(b))
        offsets=[]
        for j,(start,label,_) in enumerate(b):
            if label==a[0][1] and all(a[i%len(a)][1:]==b[(i+j)%len(b)][1:]
                                      for i in range(steps)):
                offsets.append((start-a[0][0])%q)
        if not offsets:
            return result
        result['offsets_ms']=sorted(offsets)
        seek=min((elapsed+s)%q for s in offsets)
    else:
        return result
    result.update(seek_ms=seek,added_now=at(added,seek))
    return result


def first_difference(reference, added):
    """First disagreement if both begin at zero. Inputs already validated."""
    p,a=timeline(reference)
    q,b=timeline(added)
    x,y=reference[0][0],added[0][0]
    if x!=y:
        return dict(time_ms=0,reference=x,added=y)
    def changes(period,runs):
        for start,label,_ in runs:
            if start:
                yield start,label
        if runs and runs[0][0]==0:
            yield period,runs[0][1]
    aa=list(changes(p,a))
    bb=list(changes(q,b))
    # Compare the next change of phase, skipping repeated frame labels.
    # After a shared transition, a recurring pair of run indices repeats forever.
    for i in range(1+len(aa)*len(bb)):
        if not aa and not bb:
            return None
        ta,xa=aa[i%len(aa)] if aa else (float('inf'),x)
        tb,yb=bb[i%len(bb)] if bb else (float('inf'),y)
        if aa:
            ta+=p*(i//len(aa))
        if bb:
            tb+=q*(i//len(bb))
        if ta!=tb or xa!=yb:
            return dict(time_ms=min(ta,tb),reference=xa if ta<=tb else x,
                        added=yb if tb<=ta else y)
        x,y=xa,yb
    return None


def inspect_pair(reference,added,elapsed):
    r=match(reference,added,elapsed)
    r['elapsed_ms']=elapsed
    aligned=r['any_offset'] or 0 in r['offsets_ms']
    r['first_difference_from_zero']=None if aligned else first_difference(reference,added)
    r['status']='aligned' if aligned else ('shift' if r['offsets_ms'] else 'incompatible')
    return r


def read_loop(path):
    import csv
    import io
    with open(path,'rb') as stream:
        raw=stream.read(32769)
    if len(raw)>32768 or b'\0' in raw:
        raise ValueError('Expected at most 32768 bytes without NULs')
    rows=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True)
    if next(rows,None)!=['phase','duration_ms']:
        raise ValueError('Expected phase,duration_ms')
    frames=[]
    for row in rows:
        if len(frames)>=256 or len(row)!=2 or not re.fullmatch('[1-9][0-9]{0,6}',row[1]):
            raise ValueError(f'Check columns, duration or frame limit near line {rows.line_num}')
        frames.append((row[0],int(row[1])))
    timeline(frames)
    return frames


def describe(r):
    def state(f):
        return (f"frame {f['index']} ({f['phase']}), {f['into_ms']} ms in, "
                f"{f['remaining_ms']} ms left in frame")
    yield f"Phase Match | {r['status']} | loops {r['reference_ms']} and {r['added_ms']} ms"
    diff=r['first_difference_from_zero']
    if diff:
        yield (f"Starting both at zero first differs at {diff['time_ms']} ms: "
               f"{diff['reference']} vs {diff['added']}")
    yield f"Reference at {r['elapsed_ms']} ms: "+state(r['reference_now'])
    if r['seek_ms'] is None:
        yield 'No fixed offset works. Compare phase order and total time in each phase.'
        return
    if r['any_offset']:
        yield 'Both loops have one constant phase. Any offset works.'
    else:
        yield 'Valid advances (ms): '+', '.join(map(str,r['offsets_ms']))
    yield f"Seek added loop to {r['seek_ms']} ms: "+state(r['added_now'])


def main():
    import argparse
    import csv
    import json
    parser=argparse.ArgumentParser(description='Align matching phase labels across looping animations.')
    parser.add_argument('reference')
    parser.add_argument('added')
    parser.add_argument('--elapsed',type=int,default=0,help='reference clock in whole milliseconds')
    parser.add_argument('--json',action='store_true')
    args=parser.parse_args()
    loops=[]
    for name in ('reference','added'):
        try:
            loops.append(read_loop(getattr(args,name)))
        except (ValueError,csv.Error,OSError) as exc:
            parser.error(f'{name}: {exc}')
    try:
        r=inspect_pair(*loops,args.elapsed)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(r,indent=2) if args.json else '\n'.join(describe(r)))


if __name__=='__main__':
    main()
