from terrain_gaps import audit
from itertools import product
from random import Random


def tile(i,p,kind='edge'):
    w=[0]*8
    w[int(kind=='corner')::2]=p
    return dict(tileid=i,wangid=w)


rng=Random(96)
cases=0
for kind,pair in product(['edge','corner'],[(1,2),(0,1),(4,0),(254,7)]):
    patterns=[p for p in product(pair,repeat=4) if any(p)]
    for _ in range(80):
        choices=rng.choices(patterns,k=rng.randrange(32))
        data=[tile(i,p,kind) for i,p in enumerate(choices)]
        r=audit(kind,pair,data)
        assert r['present']==len(set(choices)) and r['required']==len(patterns)
        assert r['missing']==len(set(patterns)-set(choices))
        assert [tuple(x['pattern']) for x in r['patterns']]==patterns
        for row in r['patterns']:
            p=tuple(row['pattern'])
            assert row['count']==choices.count(p)
            assert row['examples']==[i for i,q in enumerate(choices) if q==p][:5]
            if row['count']:continue
            expected={}
            for i,q in enumerate(choices):
                for angle in (90,180,270):
                    q=(q[3],q[0],q[1],q[2])
                    if p==q:expected.setdefault(angle,i)
            assert {v['clockwise']:v['tile'] for v in row['rotations']}==expected
            if choices:
                t=row['nearest']
                before=choices[t['tile']]
                assert len(t['changes'])==min(sum(a!=b for a,b in zip(p,q)) for q in choices)
                assert tuple(t['changes'].get(k,x) for k,x in zip(r['positions'],before))==p
            else:assert 'nearest' not in row
        cases+=1
r=audit('corner',[1,0],[dict(tileid=0,wangid=[0,1,0,0,0,0,0,0]),tile(1,[0]*4),tile(2,[3]*4,'corner')])
assert r['positions']==['NE','SE','SW','NW'] and r['excluded']==[1,2] and r['missing']==14
assert next(x for x in r['patterns'] if x['pattern']==[0,1,0,0])['rotations']==[dict(tile=0,clockwise=90)]
assert audit('edge',[1,2],[tile(i,p) for i,p in enumerate(product([1,2],repeat=4))])['missing']==0
bad=[('mixed',[1,2],[]),('corner',[1,1],[]),('edge',[0,255],[]),('edge',[True,2],[]),('edge',[1],[])]
for data in [None,[None],[{}],[tile(0,[1]*4)]*2,[tile(-1,[1]*4)],[tile(True,[1]*4)],
             [tile(0,[1]*4,'corner')],[tile(0,[255]*4)],[tile(0,[False]*4)],
             [dict(tileid=0,wangid=[1]*7)],[{}]*50001]:
    bad.append(('edge',[1,2],data))
for args in bad:
    try:audit(*args)
    except ValueError:pass
    else:raise AssertionError(args)
print('PASS',cases,'coverage, nearest edit and rotation comparisons, corner and complete fixtures,',len(bad),'rejects')

import json,sys,subprocess,tempfile
from pathlib import Path
from xml.etree import ElementTree
from re import findall
base=Path(__file__).resolve().parent
demo=(base/'practice.tsj').read_bytes()
runs=0
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/'input.tsj'
    out=Path(tmp)/'check.html'
    def run(data=demo,index=0,pair=(1,2),args=None,ok=True):
        global runs
        runs+=1
        f.write_bytes(data)
        cmd=[sys.executable,str(base/'terrain_gaps.py'),str(f),'--set',str(index),'--pair',*map(str,pair)]
        p=subprocess.run(cmd+(['--json'] if args is None else args),capture_output=True,text=True)
        assert p.returncode==(0 if ok else 2) and 'Traceback' not in p.stderr,p
        if ok:return json.loads(p.stdout) if args is None else p.stdout
        assert not p.stdout
    r=run()
    gaps=[x for x in r['patterns'] if not x['count']]
    assert r['present']==14 and [x['pattern'] for x in gaps]==[[1,1,2,2],[2,1,2,1]]
    assert run(b'\xef\xbb\xbf'+demo)==r
    assert run(pair=(0,1))['required']==15
    assert 'Try tile 6 turned 90' in run(args=['--sheet',str(out)])
    raw=out.read_text()
    svgs=findall('<svg.*?</svg>',raw,flags=16)
    assert len(svgs)==16
    assert [int(t.text) for t in ElementTree.fromstring(svgs[0]).findall('text')]==[1,1,2,2]
    run(args=['--sheet',str(out)],ok=False)
    assert out.read_text()==raw
    run(args=['--sheet',str(out)+'.txt'],ok=False)
    for data in [b'',b'\xff',b'[]',b'{}',b'x'*4194305,b'{"k":1,"k":2}',b'{"x":NaN}',b'['*2000+b']'*2000]:
        run(data,ok=False)
    for idx,pair in [(-1,(1,2)),(1,(1,2)),(0,(1,3)),(0,(1,1)),(0,(-1,1))]:
        run(index=idx,pair=pair,ok=False)
    for key,val in [('tilecount',15),('tilewidth',12),('image',None),('type','map'),('wangsets',[]),('tileheight',False)]:
        run(json.dumps(dict(json.loads(demo),**{key:val})).encode(),ok=False)
    for k,v in [('colors',[]),('type','mixed'),('wangtiles',[tile(0,[3]*4)]),('wangtiles',None)]:
        d=json.loads(demo)
        d['wangsets'][0][k]=v
        run(json.dumps(d).encode(),ok=False)
    d=json.loads(demo)
    d['wangsets'].append(dict(type='corner',colors=[{}],wangtiles=[tile(1,[1,0,0,0],'corner')]))
    assert run(json.dumps(d).encode(),1,(0,1))['present']==1
    subprocess.run([sys.executable,str(base/'make_sheet.py')],cwd=tmp,check=True)
    assert (Path(tmp)/'practice.png').read_bytes().startswith(b'\x89PNG')
print('PASS',runs,'CLI checks and PNG generator')
