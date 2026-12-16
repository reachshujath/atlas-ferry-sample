from world_edges import edges
from random import Random
gen=Random(178)
def box(n,x,y,w,h):
    return dict(fileName=str(n),x=x,y=y,width=w,height=h)
for i in range(500):
    boxes=[box(j,gen.randint(-5,5),gen.randint(-5,5),gen.randint(1,6),gen.randint(1,6))
           for j in range(gen.randint(1,9))]
    r=edges(boxes)
    assert r==edges(boxes[::-1])
    def points(b):
        return {(x,y) for x in range(b['x'],b['x']+b['width'])
                for y in range(b['y'],b['y']+b['height'])}
    cells={b['fileName']:points(b) for b in boxes}
    actual={tuple(o['maps']):points(o) for o in r['overlaps']}
    assert actual=={(a,b):s&t for a,s in cells.items() for b,t in cells.items() if a<b and s&t}
    seen=set()
    for e in r['edges']:
        name=e['map']
        b=boxes[int(name)]
        x,y,w,h=(b[k] for k in ('x','y','width','height'))
        for j in range(e['local_start'],e['local_end']):
            key=(name,e['side'],j)
            assert key not in seen
            seen.add(key)
            inside,outside={'north':((x+j,y),(x+j,y-1)),'south':((x+j,y+h-1),(x+j,y+h)),
                            'west':((x,y+j),(x-1,y+j)),'east':((x+w-1,y+j),(x+w,y+j))}[e['side']]
            expected=sorted(k for k,s in cells.items() if outside in s and inside not in s)
            assert expected==e['neighbors']
    assert len(seen)==sum(2*(b['width']+b['height']) for b in boxes)
a=box('a',-2,0,2,9)
r=edges([a,box('b',0,0,3,6),box('c',0,4,5,4)])
assert [e['kind'] for e in r['edges'] if e['map']=='a' and e['side']=='east']==['shared','multiple','shared','open']
assert all(e['kind']=='open' for e in edges([a,box('b',0,9,2,2)])['edges'])
for bad in [None,[],[a,a],[a]*201,[{}],[1],[dict(a,x=True)],[dict(a,height=0)],
            [dict(a,width=-1)],[dict(a,y=10**9+1)],[dict(a,fileName='\n')],[dict(a,x=0.5)]]:
    try: edges(bad)
    except ValueError: pass
    else: raise AssertionError(bad)
print('PASS 500 pixel-grid comparisons, multiple and corner cases, 12 rejects')

import json,subprocess,tempfile,sys
from pathlib import Path
base=Path(__file__).resolve().parent
demo=(base/'harbor.world').read_bytes()
checks=0
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'input.world'
    def run(data=demo,focus=None,ok=True,human=False):
        global checks
        path.write_bytes(data if isinstance(data,bytes) else json.dumps(data).encode())
        args=[sys.executable,str(base/'world_edges.py'),str(path)]
        if focus is not None:
            args+=['--focus',focus]
        if not human:
            args+=['--json']
        p=subprocess.run(args,capture_output=True,text=True,timeout=10)
        checks+=1
        assert p.returncode==(0 if ok else 2) and 'Traceback' not in p.stderr,p.stderr
        if not ok:
            assert not p.stdout
            return None
        elif human:
            return p.stdout
        return json.loads(p.stdout)
    full=run()
    assert full['overlaps']==[dict(maps=['canal.tmx','market.tmx'],x=0,y=32,width=64,height=16)]
    assert full==run(b'\xef\xbb\xbf'+demo)
    r=run(focus='pier.tmx')
    assert r['overlaps']==[] and r['span_counts']==dict(open=4,shared=2,multiple=1)
    spans=[e for e in r['edges'] if e['side']=='east']
    assert [(e['local_start'],e['local_end']) for e in spans]==[(0,64),(64,80),(80,128),(128,160)]
    assert spans[0]['peers']==[dict(map='market.tmx',side='west',local_start=32,local_end=96)]
    assert 'Overlap' in run(human=True)
    assert run(focus='tower.tmx')['span_counts']['open']==4
    assert run(focus='market.tmx')['overlaps']==full['overlaps']
    assert run(dict(maps=[box('é',0,0,1,1)]),focus='é')['focus']=='é'
    assert len(run(dict(maps=[box(i,i,0,1,1) for i in range(200)]))['edges'])==800
    dense=[box(i,-1,0,1,200) for i in range(100)]+[box(i+100,0,i,1,200-i*2) for i in range(100)]
    run(dict(maps=dense),ok=False)
    assert run(dict(maps=dense),focus='0')['span_counts']['multiple']>0
    for bad in [b'',b'\xff',b' '*1000001,b'{"maps":[],"maps":[]}',b'{"x":NaN}',b'['*2000,
                [],{},dict(maps=[a],patterns=[{}]),dict(maps=[a],type='map'),dict(maps=[a,a]),
                dict(maps=[dict(a,x=None)]),dict(maps=[dict(a,height=False)]),dict(maps=[dict(a,width=1.5)]),
                dict(maps=[dict(a,fileName='a\tb')]),dict(maps=[dict(a,fileName='x'*241)])]:
        run(bad,ok=False)
    run(focus='missing.tmx',ok=False)
print('PASS',checks,'CLI checks')
