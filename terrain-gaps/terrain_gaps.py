"""Inspect direct edge or corner coverage for one pair of Tiled terrain indexes."""
from itertools import product
from collections import defaultdict


def audit(kind,pair,tiles):
    if kind not in ('edge','corner'):
        raise ValueError('Select an edge or corner set')
    if (not isinstance(pair,(tuple,list)) or len(pair)!=2 or
            any(type(i) is not int or not 0<=i<=254 for i in pair) or pair[0]==pair[1]):
        raise ValueError('Choose two distinct terrain indexes from 0 to 254')
    if not isinstance(tiles,list) or len(tiles)>50000:
        raise ValueError('Expected at most 50000 Wang tiles')
    offset=int(kind=='corner')
    labels=['NE','SE','SW','NW'] if offset else ['N','E','S','W']
    matches=defaultdict(list)
    seen=set()
    excluded=[]
    for tile in tiles:
        if not isinstance(tile,dict):
            raise ValueError('Expected a Wang tile object')
        i=tile.get('tileid')
        w=tile.get('wangid')
        if type(i) is not int or not 0<=i<=2147483647 or i in seen:
            raise ValueError('Expected unique nonnegative local tile IDs')
        if not isinstance(w,list) or len(w)!=8 or any(type(x) is not int or not 0<=x<=254 for x in w):
            raise ValueError('Expected 8 indexes from 0 to 254')
        if any(w[1-offset::2]):
            raise ValueError('Found marks outside selected set type')
        seen.add(i)
        p=tuple(w[offset::2])
        if any(p) and all(x in pair for x in p):
            matches[p].append(i)
        else:
            excluded.append(i)
    for ids in matches.values():ids.sort()
    rows=[]
    for p in product(pair,repeat=4):
        if not any(p):continue  # All unset is background, never a required drawing.
        ids=matches.get(p,[])
        row=dict(pattern=list(p),count=len(ids),examples=ids[:5])
        if not ids:
            rotations=[]
            for n in (1,2,3):
                src=p[n:]+p[:n]
                if matches.get(src):
                    rotations.append(dict(tile=matches[src][0],clockwise=n*90))
            row['rotations']=rotations
            if matches:
                cost,near=min((sum(x!=y for x,y in zip(p,q)),q) for q in matches if any(q))
                row['nearest']=dict(tile=matches[near][0],changes={k:x for k,x,y in zip(labels,p,near) if x!=y})
        rows.append(row)
    return dict(positions=labels,required=len(rows),present=sum(r['count']>0 for r in rows),
                missing=sum(r['count']==0 for r in rows),excluded=sorted(excluded),patterns=rows)


def unique(pairs):
    obj={}
    for k,v in pairs:
        if k in obj: raise ValueError('Duplicate JSON key')
        obj[k]=v
    return obj


def invalid(value):
    raise ValueError('Invalid JSON number')


def inspect(path,index,pair):
    import json
    with open(path,'rb') as f:
        raw=f.read(4194305)
    if len(raw)>4194304:raise ValueError('Use a TSJ up to 4 MiB')
    doc=json.loads(raw.decode('utf-8-sig'),object_pairs_hook=unique,parse_constant=invalid)
    if not isinstance(doc,dict) or doc.get('type')!='tileset':
        raise ValueError('Expected an external JSON tileset')
    n=doc.get('tilecount')
    w,h=doc.get('tilewidth'),doc.get('tileheight')
    if (not isinstance(doc.get('image'),str) or not doc['image'].strip() or
            type(n)!=int or not 1<=n<=2147483647 or type(w)!=int or type(h)!=int or w<=0 or w!=h):
        raise ValueError('Use a square-cell image sheet with a positive tile count')
    sets=doc.get('wangsets')
    if not isinstance(sets,list) or not 0<=index<len(sets) or not isinstance(sets[index],dict):
        raise ValueError('Check the zero-based terrain set index')
    ws=sets[index]
    colors=ws.get('colors')
    if (not isinstance(colors,list) or not 1<=len(colors)<=254 or
            any(not isinstance(c,dict) for c in colors) or any(i>len(colors) for i in pair)):
        raise ValueError('Check color indexes against the declared colors')
    tiles=ws.get('wangtiles')
    result=audit(ws.get('type'),pair,tiles)
    if any(t['tileid']>=n or max(t['wangid'])>len(colors) for t in tiles):
        raise ValueError('Tile ID or color exceeds declared range')
    result.update(set_index=index,kind=ws['type'],pair=pair)
    return result


def describe(r):
    yield f"Terrain Gaps | Set {r['set_index']} ({r['kind']}) | Order "+' '.join(r['positions'])
    yield f"Direct patterns {r['present']}/{r['required']} | Missing {r['missing']} | Excluded tiles {len(r['excluded'])}"
    for row in r['patterns']:
        p=' '.join(map(str,row['pattern']))
        if row['count']:
            yield f"{p}   Present ({row['count']}) | IDs "+', '.join(map(str,row['examples']))
        else:
            yield f"{p}   MISSING"
            for rot in row['rotations']:
                yield f"  Try tile {rot['tile']} turned {rot['clockwise']} degrees clockwise"
            if 'nearest' in row:
                near=row['nearest']
                yield f"  Or copy tile {near['tile']} and set "+', '.join(f'{k}={v}' for k,v in near['changes'].items())
    yield 'Direct marks only. Confirm artwork, allowed transforms and intended transitions in Tiled.'


def sheet(r):
    yield """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Terrain Gaps</title><style>body{max-width:920px;margin:auto;padding:2%;color:#162e43;font:16px system-ui}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(185px,1fr));gap:10px}
article{border:1px solid #b6c5cc;padding:10px;border-radius:9px;break-inside:avoid}
b{color:#943710}svg{display:block;margin:auto}small{display:block;margin-top:4px}
@media print{main{grid-template-columns:repeat(4,1fr)}body{font-size:12px}article{padding:4px}}</style>
<h1>Terrain Gaps</h1>"""
    yield f"<p>Set {r['set_index']} &middot; {r['kind']} &middot; {r['present']} of {r['required']} direct patterns &middot; {r['missing']} missing</p>"
    yield '<p>Top is north. Numbers are color indexes. Zero means unset. Check transformed artwork in Tiled.</p><main>'
    for row in sorted(r['patterns'],key=lambda x:bool(x['count'])):
        yield '<article>'+('<b>Missing</b>' if not row['count'] else f"Present &times; {row['count']}")
        coords=[(50,15),(85,50),(50,85),(15,50)] if r['kind']=='edge' else [(85,15),(85,85),(15,85),(15,15)]
        yield '<svg width="100" height="100" viewBox="0 0 100 100"><rect x="15" y="15" width="70" height="70" fill="none" stroke="#57717d"/>'
        for (x,y),v in zip(coords,row['pattern']):
            color='#e7ebef' if v==0 else ('#9ce0cf' if v==r['pair'][0] else '#ffd490')
            yield f'<circle cx="{x}" cy="{y}" r="14" fill="{color}" stroke="#456"/><text x="{x}" y="{y+4}" font-size="12" text-anchor="middle">{v}</text>'
        yield '</svg>'
        if row['count']:
            yield '<small>IDs '+', '.join(map(str,row['examples']))+'</small>'
        elif 'nearest' in row:
            v=row['nearest']
            yield f"<small>Copy {v['tile']} &middot; "+', '.join(f'{k}={x}' for k,x in v['changes'].items())+'</small>'
            if row['rotations']:
                a=row['rotations'][0]
                yield f"<small>Or turn {a['tile']} by {a['clockwise']}&deg; clockwise</small>"
        yield '</article>'
    yield '</main></html>'


if __name__=='__main__':
    import argparse,json
    ap=argparse.ArgumentParser(description='Check direct terrain markings in a Tiled TSJ.')
    ap.add_argument('file')
    ap.add_argument('--set',type=int,required=True)
    ap.add_argument('--pair',type=int,nargs=2,required=True)
    opts=ap.add_mutually_exclusive_group()
    opts.add_argument('--json',action='store_true')
    opts.add_argument('--sheet',help='New HTML checklist')
    args=ap.parse_args()
    try:
        r=inspect(args.file,args.set,args.pair)
        if args.sheet:
            if not args.sheet.lower().endswith('.html'):raise ValueError('Use a new .html filename')
            with open(args.sheet,'x',encoding='utf-8') as f:f.write('\n'.join(sheet(r)))
        print(json.dumps(r,indent=2) if args.json else '\n'.join(describe(r)))
    except (ValueError,OSError,RecursionError) as e:
        ap.error(str(e))
