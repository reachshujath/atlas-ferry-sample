"""Re-anchor orthogonal tile objects without moving their rotated corners."""
import argparse
import csv
import io
import json
import math
import re

POINTS=dict(zip('topleft top topright left center right bottomleft bottom bottomright'.split(),
                [(x,y) for y in (0,.5,1) for x in (0,.5,1)]))


def convert(x,y,width,height,degrees,source,target):
    if any(type(v) not in (int,float) or not -1e8<=v<=1e8 for v in (x,y,width,height,degrees)):
        raise ValueError('Use finite numbers of magnitude at most 100000000')
    if min(width,height)<=0:
        raise ValueError('Width and height must be positive')
    if source=='unspecified': source='bottomleft'
    if source not in POINTS or target not in POINTS:
        raise ValueError('Check the anchor names')
    a,b=POINTS[source]
    theta=math.radians(degrees%360)
    c,s=math.cos(theta),math.sin(theta)
    if degrees%90==0:
        c,s=round(c),round(s)

    def project(key):
        u,v=POINTS[key]
        dx=(u-a)*width
        dy=(v-b)*height
        return [x+dx*c-dy*s,y+dx*s+dy*c]

    pos=project(target)
    corners=[project(k) for k in ('topleft','topright','bottomright','bottomleft')]
    xs,ys=zip(*corners)
    return dict(source=source,target=target,original=[x,y],position=pos,
                delta=[pos[0]-x,pos[1]-y],degrees=degrees,width=width,height=height,
                corners=corners,bounds=[min(xs),min(ys),max(xs),max(ys)])


def parse_number(v):
    if not re.fullmatch(r'-?(?:0|[1-9][0-9]{0,8})(?:\.[0-9]{1,8})?',v):
        raise ValueError('Use decimal numbers with up to eight fractional digits')
    return float(v)


def read(path,target):
    with open(path,'rb') as f:
        raw=f.read(131073)
    if len(raw)>131072 or b'\0' in raw:
        raise ValueError('Use UTF-8 up to 128 KiB without null bytes')
    rows=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True)
    if next(rows,None)!=['object','x','y','width','height','degrees','anchor']:
        raise ValueError('Expected object,x,y,width,height,degrees,anchor')
    objects={}
    for n,row in enumerate(rows,2):
        if n>1001 or len(row)!=7 or not re.fullmatch('[A-Za-z0-9_.-]{1,48}',row[0]) or row[0] in objects:
            raise ValueError(f'Record {n}: check columns, unique object code and 1000-object limit')
        try:
            objects[row[0]]=convert(*map(parse_number,row[1:6]),row[6],target)
        except ValueError as exc:
            raise ValueError(f'Record {n}: {exc}') from exc
    if not objects:raise ValueError('Supply at least one object')
    return objects


def display(objects):
    def fmt(pair):
        return ', '.join(str(round(x,8)) for x in pair)
    yield 'Anchor Shift | Pixels, +Y down | Keep the original clockwise angle'
    for name,r in objects.items():
        yield f"\n{name} | {r['source']} -> {r['target']} | {r['degrees']} degrees"
        yield '  Position: '+fmt(r['position'])+' | Change: '+fmt(r['delta'])
        yield '  Bounds (left, top, right, bottom): '+fmt(r['bounds'])
        yield '  Corners (TL, TR, BR, BL): '+' / '.join(fmt(p) for p in r['corners'])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('file')
    ap.add_argument('--target',choices=sorted(POINTS),default='center')
    ap.add_argument('--json',action='store_true')
    args=ap.parse_args()
    try:
        result=read(args.file,args.target)
    except (ValueError,OSError,csv.Error) as exc:
        ap.error(str(exc))
    print(json.dumps(result,indent=2) if args.json else '\n'.join(display(result)))
