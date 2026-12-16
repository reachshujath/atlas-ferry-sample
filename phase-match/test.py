from phase_match import inspect_pair
from phase_match import match
from math import lcm
from random import Random
rng=Random(91)
def samples(rows):
    return ''.join(k*d for k,d in rows)
def random_loop():
    return [(rng.choice('ABC'),rng.randint(1,4)) for _ in range(rng.randint(1,6))]
for i in range(1000):
    a=random_loop()
    b=random_loop()
    if i%3==0:
        n=rng.randrange(len(a))
        b=(a[n:]+a[:n])*rng.randint(1,3)
    x,y=samples(a),samples(b)
    t=rng.randrange(10**14)
    r=match(a,b,t)
    delta=inspect_pair(a,b,t)["first_difference_from_zero"]
    expected=next((j for j in range(lcm(len(x),len(y))) if x[j%len(x)]!=y[j%len(y)]),None)
    assert (delta["time_ms"] if delta else None)==expected
    offsets=[s for s in range(len(y)) if all(x[j%len(x)]==y[(j+s)%len(y)]
              for j in range(lcm(len(x),len(y))))]
    assert offsets==(list(range(len(y))) if r['any_offset'] else r['offsets_ms'])
    assert r['seek_ms']==min(((t+s)%len(y) for s in offsets),default=None)
    if offsets:
        assert r['added_now']['phase']==r['reference_now']['phase']==x[t%len(x)]
        frame=r['added_now']
        assert sum(d for _,d in b[:frame['index']])+frame['into_ms']==r['seek_ms']
a=[('A',100),('B',200)]
assert match(a,[('A',50),('B',200),('A',50)],100)['seek_ms']==50
assert match(a,a*2,300)['offsets_ms']==[0,300]
assert match(a,[('B',100),('A',200)],0)['seek_ms'] is None
assert match([('A',3)],[('A',2)],1)['any_offset']
assert match(a,a,300)['added_now']['index']==0
for invalid in [[],None,[('A',1)]*257,[('x',)],[(' ',1)],[('A',0)],[('A',True)],
                [('A',1.2)],[('A',1000001)]]:
    try: match(a,invalid,0)
    except ValueError: pass
    else: raise AssertionError(invalid)
for t in [-1,True,1.1,10**15+1]:
    try: match(a,a,t)
    except ValueError: pass
    else: raise AssertionError(t)
print('PASS 1000 brute-force comparisons, five targeted, 13 invalid cases')

import json,sys,subprocess,tempfile
from pathlib import Path
base=Path(__file__).resolve().parent
straight=(base/'straight.csv').read_bytes()
bend=(base/'bend.csv').read_bytes()
drift=(base/'drift.csv').read_bytes()
header=b'phase,duration_ms\n'
checks=0
with tempfile.TemporaryDirectory() as directory:
    p=Path(directory)/'a.csv'
    q=Path(directory)/'b.csv'
    def run(a=straight,b=bend,t=475,human=False,ok=True):
        global checks
        p.write_bytes(a)
        q.write_bytes(b)
        cmd=[sys.executable,str(base/'phase_match.py'),str(p),str(q),'--elapsed',str(t)]
        proc=subprocess.run(cmd if human else cmd+['--json'],capture_output=True,text=True,timeout=8)
        checks+=1
        assert proc.returncode==(0 if ok else 2) and 'Traceback' not in proc.stderr,proc.stderr
        if not ok:
            assert not proc.stdout
        elif human:
            return proc.stdout
        else:
            return json.loads(proc.stdout)
    r=run()
    assert r['offsets_ms']==[200] and r['seek_ms']==75 and r['status']=='shift'
    assert r['added_now']==dict(phase='middle',index=0,into_ms=75,remaining_ms=75)
    assert run(b=drift)['first_difference_from_zero']['time_ms']==240
    assert 'No fixed offset' in run(b=drift,human=True)
    assert run(b=straight)['status']=='aligned'
    assert run(t=100)['seek_ms']==0
    assert run(t=10**15)['seek_ms']==(10**15+200)%300
    assert 'Any offset' in run(header+b'Z,3',header+b'Z,1',human=True)
    assert run(header+b'Z,1',header+b'Y,2')['seek_ms'] is None
    assert run(b'\xef\xbb\xbf'+straight.replace(b'\n',b'\r\n'))==r
    assert run(b=header+b'middle,80\nmiddle,70\nexit,50\nentry,100')['offsets_ms']==[200]
    big=header+b'A,1000000\nB,1000000\n'*128
    assert len(run(big,big)['offsets_ms'])==128
    for bad in [b'',header,b'\xff',b'\x00',b'x'*32769,b'bad\nZ,1',header+b'Z,1\n'*257,
                header+b'Z,0',header+b'Z,1000001',header+b'Z,-1',header+b'X,1.5',header+b' ,3',
                header+b'Z,1,2',header+b'"x,1',header+b'\n']:
        run(a=bad,ok=False)
    run(b=header+b'X,',ok=False)
    for v in (-1,10**15+1,'1.5','abc'):
        run(t=v,ok=False)
print('PASS',checks,'CLI checks')
