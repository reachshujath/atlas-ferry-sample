from batch_stops import solve
from random import Random
from math import factorial


def enumerate_groups(data,slots,limit):
    scores=[]
    groups=[]
    def visit(i):
        if i==len(data):
            scores.append((len(groups),sum(len({s for j in g for s in data[j][1]}) for g in groups)))
            return
        for g in groups:
            if len(g)<slots and sum(sum(data[j][1].values()) for j in g+[i])<=limit:
                g.append(i)
                visit(i+1)
                g.pop()
        groups.append([i])
        visit(i+1)
        groups.pop()
    visit(0)
    other=min(scores,key=lambda s:s[::-1])
    return min(scores),scores.count(min(scores)),other,scores.count(other)


rng=Random(93)
for _ in range(500):
    data=[(str(i),{s:rng.randint(1,3) for s in rng.sample('ABCDE',rng.randint(1,3))})
          for i in range(rng.randint(1,7))]
    slots=rng.randint(1,5)
    limit=rng.randint(9,20)
    exp,ties,other,nt=enumerate_groups(data,slots,limit)
    r=solve(data,slots,limit)
    b=r['optimal']
    assert exp==(b['rounds'],b['visits']) and ties==r['ties']
    alt=r['visits_first']
    assert other==(alt['rounds'],alt['visits']) and nt==r['visits_first_ties']
    for v in (alt,b):
        for k in ('rounds','visits'):assert v[k+'_delta']==v[k]-r['original'][k]
    for x in (b,r['original'],alt):
        assert sorted(i for g in x['batches'] for i in g['orders'])==sorted(dict(data))
        for g in x['batches']:
            assert len(g['orders'])<=slots
            assert sum(sum(dict(data)[i].values()) for i in g['orders'])==g['units']<=limit
            assert g['stops']==len({s for i in g['orders'] for s in dict(data)[i]})
    assert [i for g in r['original']['batches'] for i in g['orders']]==list(dict(data))
d=[(str(i),{c:1}) for i,c in enumerate('ABAB')]
r=solve(d,2,2)
assert r['optimal']['visits']==2 and r['original']['visits']==4
assert solve([('X',{'Q':3}),('Y',{'P':1})],2,2)['blocked']==['X']
assert solve([(str(i),{'S':1}) for i in range(12)],3,12)['ties']==factorial(12)//(6**4*24)
# Two rounds can require more visits than the original three.
d2=[('A',{'b':2}),('B',{'b':2}),('C',{'a':3}),('D',{'a':3})]
r=solve(d2,2,5)
assert r['original']['rounds']==3 and r['original']['visits']==3
assert r['optimal']['rounds']==2 and r['optimal']['visits']==4
bad=[([],1,2),(d,0,5),(d,True,3),(d,13,2),(d,1,0),(d,1,1.5),(d+d,2,3),(d*4,1,3)]
bad.extend([([v],1,2) for v in [('x',{}),('a b',{'A':1}),('x',{'A':0}),('x',{'A':True}),
                              ('x',{'A':-1}),('x',{'':2}),('x',[]),None,('x',)]])
for args in bad:
    try:solve(*args)
    except ValueError:pass
    else:raise AssertionError(args)
print('PASS 500 partition comparisons, queue, blocked, 12-order ties, tradeoff and',len(bad),'rejects')

from pathlib import Path
import tempfile,subprocess,json,sys
base=Path(__file__).resolve().parent
example=(base/'queue.csv').read_bytes()
trade=(base/'tradeoff.csv').read_bytes()
h=example.splitlines()[0]+b'\n'
runs=0
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/'queue.csv'
    def run(data=example,slots=2,capacity=5,human=False,ok=True):
        global runs
        runs+=1
        f.write_bytes(data)
        args=[sys.executable,str(base/'batch_stops.py'),str(f),'--slots',str(slots),'--capacity',str(capacity)]
        p=subprocess.run(args if human else args+['--json'],capture_output=True,text=True)
        assert p.returncode==(0 if ok else 2) and 'Traceback' not in p.stderr,p
        if not ok:
            assert not p.stdout
            return
        return p.stdout if human else json.loads(p.stdout)
    r=run()
    assert r['optimal']['visits_delta']==-2 and not r['tradeoff']
    assert r['optimal']['batches'][0]['orders']==['001','003']
    assert run(b'\xef\xbb\xbf'+example.replace(b'\n',b'\r\n'))==r
    t=run(trade)
    assert t['tradeoff'] and t['ties']==2 and t['visits_first_ties']==1
    assert t['optimal']['rounds_delta']==-1 and t['optimal']['visits_delta']==1
    assert 'rounds -1, visits +1' in run(trade,human=True)
    assert 'Tradeoff' not in run(human=True)
    assert run(trade,capacity=2)['excess_units']=={'003':1,'004':1}
    assert 'No whole-order plan' in run(trade,capacity=1,human=True)
    multi=h+b'Q,A,1\nA,B,1\nQ,C,4'
    assert run(multi)['original']['batches'][0]==dict(orders=['Q'],units=5,stops=2)
    assert run(multi,capacity=4)['blocked']==['Q']
    assert run(h+b'Z,X,10000',1,10000)['optimal']['visits']==1
    assert run(h+b'a,X,1\nA,x,1')['optimal']['visits']==2
    big=h+b''.join(f'{i},S{j},1\n'.encode() for i in range(12) for j in range(32))
    assert run(big,12,384)['optimal']['rounds']==1
    for data in [b'',b'\xff',b'\0',h,b'bad',h+b'"a,b,1',h+b'\n',h+b'x,A',h+b'a,b,2,3',h+b'a,b,1\na,b,1',
                 h+b',X,1',h+b'Z,,1',h+b'=A,B,1',h+b'A, B,1',h+b'x'*33+b',B,1',b'x'*32769,
                 big+b'12,A,1',big+b'0,S32,1']:
        run(data,ok=False)
    for n in [b'-1',b'0',b'1.5',b'01',b' 1',b'1e4',b'10001',b'100000',b'']:
        run(h+b'X,Y,'+n,ok=False)
    for s,c in [(0,1),(13,1),(1,0),(1,10001),('2.0',4),(1,'X')]:
        run(slots=s,capacity=c,ok=False)
print('PASS',runs,'CLI checks')
