"""Crop Check 1.0. Review a proposed rectangle in an infinite Tiled map."""
import json,sys
from pathlib import Path


def integer(value):
    if type(value) is not int or not -2147483648 <= value <= 2147483647:
        raise ValueError('expected signed 32-bit integer')
    return value


def inspect_layer(layer,box):
    x,y,w,h=map(integer,box)
    if min(w,h)<1:
        raise ValueError('crop size must be positive')
    left,top,right,bottom=x,y,x+w,y+h
    outside=total=0
    samples=[]
    seen=set()
    chunks=layer.get('chunks')
    if type(chunks)!=list or 'data' in layer:
        raise ValueError('need chunked layer')
    for chunk in chunks:
        x0,y0,cols,rows=[integer(chunk[k]) for k in ('x','y','width','height')]
        data=chunk['data']
        if min(cols,rows)<1 or type(data)!=list or len(data)!=cols*rows:
            raise ValueError('need complete array of tile IDs')
        if len(seen)+len(data)>500000:
            raise ValueError('too many cells')
        for i,gid in enumerate(data):
            a,b=x0+i%cols,y0+i//cols
            if (a,b) in seen:
                raise ValueError('overlapping chunks')
            seen.add((a,b))
            if type(gid)!=int or not 0<=gid<=0xffffffff or (gid and not (gid&0x0fffffff)):
                raise ValueError('invalid tile ID')
            if not gid:
                continue
            total+=1
            if not (x<=a<x+w and y<=b<y+h):
                outside+=1
                if len(samples)<8:
                    samples.append((a,b))
                left,top=min(left,a),min(top,b)
                right,bottom=max(right,a+1),max(bottom,b+1)
    return dict(id=layer['id'],placements=total,outside=outside,samples=samples,
                expand=[x-left,y-top,right-x-w,bottom-y-h])


def review(doc,box):
    if doc.get('infinite') is not True or doc.get('orientation')!='orthogonal':
        raise ValueError('expected orthogonal infinite map')
    reports=[]
    skipped=[]
    def visit(layers):
        for layer in layers:
            if any(layer.get(k,0)!=0 for k in ('x','y','offsetx','offsety')):
                raise ValueError('offsets unsupported')
            kind=layer['type']
            if kind=='group':
                visit(layer['layers'])
            elif kind=='tilelayer':
                reports.append(inspect_layer(layer,box))
            elif kind in ('imagelayer','objectgroup'):
                skipped.append(layer['id'])
            else:
                raise ValueError('unknown layer')
    visit(doc['layers'])
    if not reports:
        raise ValueError('no tile layers')
    return dict(layers=reports,excluded=skipped,outside=sum(r['outside'] for r in reports),
                expand=list(map(max,zip(*(r['expand'] for r in reports)))))


def unique(items):
    out={}
    for k,v in items:
        if k in out:
            raise ValueError('duplicate JSON field')
        out[k]=v
    return out


def validate(doc):
    if not isinstance(doc,dict) or doc.get('type')!='map':
        raise ValueError('expected Tiled JSON map')
    seen=set()
    cells=chunks=0

    def visit(layers,depth):
        nonlocal cells,chunks
        if depth>32 or not isinstance(layers,list):
            raise ValueError('invalid or overly deep layer list')
        for layer in layers:
            if not isinstance(layer,dict):
                raise ValueError('invalid layer')
            k=integer(layer['id'])
            if k<=0 or k in seen or len(seen)>=1000:
                raise ValueError('expected up to 1000 unique positive layer IDs')
            seen.add(k)
            kind=layer['type']
            if kind=='group':
                visit(layer['layers'],depth+1)
                continue
            if kind!='tilelayer':
                continue
            if layer.get('encoding','csv')!='csv' or layer.get('compression','')!='':
                raise ValueError('use uncompressed numeric arrays')
            if not isinstance(layer.get('chunks'),list):
                raise ValueError('expected a chunks array')
            for c in layer['chunks']:
                if not isinstance(c,dict) or not isinstance(c.get('data'),list):
                    raise ValueError('expected numeric chunk arrays')
                if c.get('encoding','csv')!='csv' or c.get('compression','')!='':
                    raise ValueError('encoded chunks unsupported')
                chunks+=1
                cells+=len(c['data'])
                if chunks>20000 or cells>500000:
                    raise ValueError('map exceeds chunk or cell limit')
    visit(doc['layers'],1)


def report(doc,box):
    validate(doc)
    r=review(doc,box)
    x,y,w,h=box
    l,t,right,bottom=r['expand']
    r.update(requested=box,suggested=[x-l,y-t,w+l+right,h+t+bottom],
             placements=sum(layer['placements'] for layer in r['layers']),
             scope='Tile cells only, including hidden layers. Check objects and artwork separately.')
    return r


DEMO=dict(type='map',orientation='orthogonal',infinite=True,layers=[
    dict(type='tilelayer',id=1,chunks=[dict(x=-1,y=0,width=4,height=1,data=[1,2,0,3])]),
    dict(type='group',id=2,layers=[
        dict(type='tilelayer',id=3,visible=False,chunks=[
            dict(x=0,y=-1,width=1,height=4,data=[1,0,2,1])])]),
    dict(type='objectgroup',id=4,objects=[])])
USAGE='python crop_check.py (--demo | map.tmj x y width height) [--json]'


def show(r):
    print(r['scope'])
    print('Requested x y width height:', *r['requested'])
    print('Outside:',r['outside'],'of',r['placements'],'placements')
    for row in r['layers']:
        print('Layer',row['id'],'| outside',row['outside'],'of',row['placements'])
        if row['samples']:
            print('  Outside examples (x, y):',*row['samples'])
    if r['excluded']:
        print('Excluded object/image layer IDs:',*r['excluded'])
    if not r['placements']:
        print('No painted tile cells found.')
    print('Grow left top right bottom:',*r['expand'])
    print('Suggested x y width height:',*r['suggested'])


def main(args):
    if args in (['--help'],['-h']):
        print(USAGE)
        return 0
    raw=args[-1:]==['--json']
    args=args[:-1] if raw else args
    try:
        if args==['--demo']:
            result=report(DEMO,[0,0,2,2])
        elif len(args)==5 and not args[0].startswith('-'):
            import re
            if not all(re.fullmatch('-?[0-9]{1,10}',s) for s in args[1:]):
                raise ValueError('supply integer tile coordinates and dimensions')
            p=Path(args[0])
            if not p.is_file():
                raise ValueError('choose a regular map file')
            with p.open('rb') as f:
                data=f.read(8*1024*1024+1)
            if len(data)>8*1024*1024:
                raise ValueError('map exceeds 8 MiB')
            doc=json.loads(data.decode('utf-8-sig'),object_pairs_hook=unique,
                           parse_constant=invalid_number)
            result=report(doc,list(map(int,args[1:])))
        else:
            raise ValueError(USAGE)
    except (OSError,UnicodeError,KeyError,TypeError,json.JSONDecodeError,RecursionError):
        print('Check access, UTF-8 JSON and required Tiled fields.',file=sys.stderr)
        return 2
    except ValueError as exc:
        print(str(exc),file=sys.stderr)
        return 2
    if raw:
        print(json.dumps(result))
    else:
        show(result)
    return 0


def invalid_number(value):
    raise ValueError('nonfinite value in JSON')


if __name__=='__main__':
    sys.exit(main(sys.argv[1:]))
