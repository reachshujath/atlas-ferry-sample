from origin_plan import plan
from random import Random
from itertools import product
rng=Random(145)
for trial in range(600):
    n=rng.randint(1,6)
    sites=list('ABCDEF'[:n])
    rows=[[str(i),rng.randint(1,5)]+[rng.choice([None,0,1,2,3]) for _ in sites]
          for i in range(rng.randint(1,5))]
    out=plan(sites,rows)
    for key in ['confirmed','optimistic']:
        r=out[key]
        sizes=[]
        for mask in product([0,1],repeat=n):
            if all(sum((v if v!=None else (d if key=='optimistic' else 0))*x
                       for v,x in zip(stock,mask))>=d for sku,d,*stock in rows):
                sizes.append(sum(mask))
        if not sizes:
            assert r is None
            continue
        assert r['count']==min(sizes) and r['choices']==sizes.count(min(sizes))
        assert len(r['sites'])==len(set(r['sites']))==r['count']
        for sku,d,*stock in rows:
            items=r['allocation'][sku]
            assert sum(items.values())==d
            for loc,q in items.items():
                assert loc in r['sites'] and q>0
                cap=stock[sites.index(loc)]
                if cap is None: assert key=='optimistic' and (sku,loc,q) in r['verify']
                else: assert q<=cap
s=['A','B']
assert plan(s,[['x',2,1,1],['y',1,0,1]])['confirmed']['count']==2
assert plan(s,[['x',1,1,None],['y',1,0,1]])['status']=='could_reduce'
assert plan(s,[['x',2,None,1]])['status']=='unconfirmed'
assert plan(s,[['x',3,1,1]])['shortages']=={'x':1}
assert plan(s,[['x',1,1,None]])['status']=='minimum_proven'
for sites,rows in [([],[]),(s,[]),(['A','A'],[['x',1,1,1]]),(s,[[]]),(s,[['x',1,1,1]]*2),
                   (s,[['x',0,0,1]]),(s,[['x',1,True,0]]),(s,[['x',1,-1,1]]),
                   (s,[['bad id',1,0,1]]),(s,[['x',1,0,1000001]]),(s,[['x',1,1,0]]*101),
                   ([str(i) for i in range(13)],[[1]])]:
    try: plan(sites,rows)
    except ValueError: pass
    else: raise AssertionError('bad input accepted')
print('PASS 600 exhaustive subset comparisons for both bounds, five targeted, 12 rejects')

import subprocess, sys, json, tempfile
from pathlib import Path
base=Path(__file__).resolve().parent
data=(base/'order.csv').read_bytes()
checks=0
with tempfile.TemporaryDirectory() as tmp:
    file=Path(tmp)/'order.csv'
    def run(contents=data,valid=True,human=False):
        global checks
        file.write_bytes(contents)
        args=[sys.executable,str(base/'origin_plan.py'),str(file)]
        p=subprocess.run(args if human else args+['--json'],capture_output=True,text=True)
        checks+=1
        assert p.returncode==(0 if valid else 2) and 'Traceback' not in p.stderr,p.stderr
        if not valid:
            assert not p.stdout
        elif not human:
            return json.loads(p.stdout)
        return p.stdout
    r=run()
    assert r['confirmed']['count']==2 and r['confirmed']['choices']==2
    assert r['optimistic']['verify']==[['CAP','North',2]]
    assert r['single_site']['North']['status']=='check'
    assert r['single_site']['South']['deficits']=={'TEE':2}
    assert 'Hypothetical only' in run(human=True)
    assert run(data.replace(b'?',b'2'))['confirmed']['sites']==['North']
    assert run(data.replace(b'?',b'0'))['status']=='minimum_proven'
    assert run(b'\xef\xbb\xbf'+data.replace(b'\n',b'\r\n'))==r
    h=b'sku,demand,A,B\n'
    assert run(h+b'001,3,?,1')['status']=='unconfirmed'
    assert run(h+b'001,3,1,1')['shortages']=={'001':1}
    assert run(h+b'001,3,2,1')['confirmed']['allocation']=={'001':{'A':2,'B':1}}
    assert run(h+b'Z,1,1,1')['confirmed']['sites']==['A']
    assert run(h+b'Z,1,1,1')['confirmed']['choices']==2
    assert 'Confirmed stock' not in run(h+b'X,1,?,?',human=True)
    assert 'Known shortages' in run(h+b'X,5,0,0',human=True)
    big=('sku,demand,'+','.join('L'+str(i) for i in range(12))+'\n'+
         ''.join(f'S{i},12'+',1'*12+'\n' for i in range(100))).encode()
    assert run(big)['confirmed']['count']==12
    for bad in [b'',b'\0',b'\xff',b'x'*100001,h,h+b'\n',h+b'a,2,1',h+b'"x,2,1,1',
                data+data.splitlines()[1],big+big.splitlines()[1],b'sku,demand,A,A\nq,1,1,1',
                b'sku,demand,sku\nq,1',b'item,demand,A\nq,1,1',h+b'q,?,1,1',h+b'q,0,1,1',
                h+b'=x,1,1,1',h+b'q,1,1,1,1']:
        run(bad,False)
    for val in [b'',b'-2',b'1.2',b'1e3',b' 1',b'01',b'1000001',b'NA']:
        run(h+b'X,1,1,'+val,False)
print('PASS',checks,'CLI checks')
