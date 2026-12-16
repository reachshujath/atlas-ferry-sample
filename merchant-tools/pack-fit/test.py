from pack_fit import fit
from random import Random
from itertools import product
from math import comb
rng=Random(712)
for _ in range(700):
    size=rng.randint(1,14)
    rows=[(str(i),rng.randrange(7),rng.randrange(8),rng.randint(1,3),rng.randint(3,8),rng.randint(1,4))
          for i in range(rng.randint(1,5))]
    out=fit(rows,size)
    options=[[q for q in range(stock+1) if not q or (lo<=q<=hi and q%step==0)]
             for sku,want,stock,lo,hi,step in rows]
    reachable=[v for v in product(*options) if sum(v)<=size]
    assert max(map(sum,reachable))==out['largest_reachable_at_most_target']
    choices=[v for v in reachable if sum(v)==size]
    assert out['ways']==len(choices)
    if not choices:
        assert out['solution'] is None and out['status']=='impossible'
        continue
    def score(v):
        changes=[abs(x-row[1]) for x,row in zip(v,rows)]
        return sum(changes),sum(1 for x in changes if x)
    best=min(map(score,choices))
    assert (out['unit_edits'],out['lines_changed'])==best
    assert out['best_count']==sum(score(v)==best for v in choices)
    v=tuple(out['solution'][r[0]] for r in rows)
    assert v in choices and score(v)==best
    assert (out['status']=='valid')==(best==(0,0))
assert fit([(str(i),0,200,1,200,1) for i in range(30)],200)['ways']==comb(229,29)
assert fit([('A',3,4,1,4,2),('B',3,4,1,4,2)],6)['best_count']==2
assert fit([('A',3,4,1,4,2)],3)['status']=='impossible'
a=[('A',0,3,1,3,1)]
bad=[(a,0),(a,201),(a,True),([],1),(a*2,2),(a*31,3),([()],1)]
for i,v in enumerate(['bad name',201,-1,0,0,0]):
    row=list(a[0])
    row[i]=v
    bad.append(([row],1))
for args in bad:
    try: fit(*args)
    except ValueError:pass
    else:raise AssertionError(args)
print('PASS 700 exhaustive comparisons, 30 by 200 stress count, tie, infeasible and 13 rejects')

from pathlib import Path
import json,subprocess,sys,tempfile
base=Path(__file__).resolve().parent
example=(base/'stationery.csv').read_bytes()
header=example.splitlines()[0]+b'\n'
checks=0
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'items.csv'
    def run(data=example,size=6,ok=True,human=False):
        global checks
        path.write_bytes(data)
        args=[sys.executable,str(base/'pack_fit.py'),str(path),'--size',str(size)]
        p=subprocess.run(args if human else args+['--json'],capture_output=True,text=True)
        checks+=1
        assert p.returncode==(0 if ok else 2) and 'Traceback' not in p.stderr,p.stderr
        if not ok:
            assert not p.stdout
            return
        return p.stdout if human else json.loads(p.stdout)
    r=run()
    assert r['ways']=='3' and r['best_count']=='1'
    assert r['solution']=={'PEN':4,'PAD':2,'CARD':0} and r['unit_edits']==2
    assert r['issues']['PAD']==['stock','multiple']
    assert run(size=5)['reachable_sizes']==[2,4]
    assert run(size=5)['cause']=='rules_block_target'
    assert run(size=10)['cause']=='stock_below_target'
    assert run(example.replace(b'PAD,3,2',b'PAD,3,1').replace(b'PEN,3,4',b'PEN,3,3'))['cause']=='stock_distribution'
    assert run(b'\xef\xbb\xbf'+example.replace(b'\n',b'\r\n'))==r
    assert run(header+b'001,6,7,1,10,1')['solution']=={'001':6}
    assert run(header+b'X,0,0,1,2,1')['solution'] is None
    assert run(header+b'X,0,6,3,6,2',size=3)['cause']=='rules_block_target'
    assert run(header+b'X,0,6,3,6,2',size=4)['solution']=={'X':4}
    assert 'PEN: 3 -> 4' in run(human=True)
    assert 'smaller sizes: 2, 4' in run(size=5,human=True)
    assert run(header+b'A,0,1,1,1,1\nB,0,1,1,1,1',1)['best_count']=='2'
    big=header+b''.join(f'{i},0,200,1,200,1\n'.encode() for i in range(30))
    assert run(big,200)['ways']==str(comb(229,29))
    for data in [header,b'',b'\xff',b'\x00',b'x'*16385,b'wrong',header+b'\n',example+example.splitlines()[1],
                 header+b'"A,0,1,1,1,1',big+b'A,0,1,1,1,1',header+b'A,0,1,1,1',header+b'=A,0,1,1,1,1']:
        run(data,ok=False)
    for val in [b'',b'-1',b'1.0',b'01',b' 1',b'10001',b'1e3']:
        run(header+b'S,0,'+val+b',1,2,1',ok=False)
    for size in [-1,0,201,'1.2','many']:
        run(size=size,ok=False)
print('PASS',checks,'CLI checks')
