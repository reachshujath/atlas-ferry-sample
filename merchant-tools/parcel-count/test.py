from parcel_count import plan
from random import Random


def enumerate_partitions(ws,capacity):
    loads=[]
    best=len(ws)+1
    def visit(i):
        nonlocal best
        if i==len(ws):
            best=min(best,len(loads))
            return
        w=ws[i]
        for j in range(len(loads)):
            if w+loads[j]<=capacity:
                loads[j]+=w
                visit(i+1)
                loads[j]-=w
        if w<=capacity:
            loads.append(w)
            visit(i+1)
            loads.pop()
    visit(0)
    return best if best<=len(ws) else None


rng=Random(74)
for case in range(600):
    payload=rng.randint(3,50)
    tare=rng.randint(0,9)
    weights=[rng.randint(1,payload+int(case%4==0)*3) for i in range(rng.randint(1,8))]
    ceiling=rng.randint(1,180)
    result=plan(weights,payload+tare,tare,ceiling)
    target=enumerate_partitions(weights,payload)
    assert target==result['minimum_parcels']
    if target is None:
        assert result['overweight_indices']==[i for i,w in enumerate(weights) if w>payload]
        assert result['gross'] is None and result['status']=='overweight_unit'
        continue
    assert sorted(i for p in result['parcels'] for i in p['indices'])==list(range(len(weights)))
    for p in result['parcels']:
        assert p['gross']==sum(weights[i] for i in p['indices'])+tare
        assert p['remaining']==payload+tare-p['gross']>=0
    assert result['gross']==sum(weights)+target*tare
    assert result['shipment_excess']==max(0,result['gross']-ceiling)
    assert result['status']==('packed' if result['gross']<=ceiling else 'shipment_exceeded')
assert plan([6]*3,10)['minimum_parcels']==3
assert plan([6,5,3,2,2,2],10)['minimum_parcels']==2
assert plan([200]*3,500)['minimum_parcels']==2
assert plan([400]*2,500,100,1000)['status']=='packed'
assert plan([400]*2,500,100,999)['shipment_excess']==1
assert plan([401,1],500,100)['overweight_indices']==[0]
assert plan([5]*16,10)['minimum_parcels']==8
invalid=[([],1),([1]*17,5),([0],4),([True],5),([1.2],4),([2],True),([1],1,1),
         ([1],5,-1),([1],5,0,0),([1],5,False),([1],5,0,True),([10000001],4),(None,3)]
for args in invalid:
    try:plan(*args)
    except ValueError:pass
    else:raise AssertionError(args)
print('PASS 600 exhaustive comparisons, 7 targeted including 16 units and',len(invalid),'rejects')

from pathlib import Path
import tempfile,subprocess,sys,json
from collections import Counter
base=Path(__file__).resolve().parent
example=(base/'order.csv').read_bytes()
h=example.splitlines()[0]+b'\n'
runs=0
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'order.csv'
    sheet=Path(tmp)/'result.html'
    def run(data=example,limit=1100,tare=100,shipment=None,options=None,ok=True):
        global runs
        runs+=1
        path.write_bytes(data)
        args=[sys.executable,str(base/'parcel_count.py'),str(path),'--limit',str(limit),'--tare',str(tare)]
        if shipment is not None:args+=['--shipment',str(shipment)]
        args+=['--json'] if options is None else options
        p=subprocess.run(args,capture_output=True,text=True)
        assert p.returncode==(0 if ok else 2) and 'Traceback' not in p.stderr,p
        if not ok:
            assert not p.stdout
            return
        return json.loads(p.stdout) if options is None else p.stdout
    r=run()
    assert r['gross']==2200 and r['minimum_parcels']==2 and r['shipment_excess'] is None
    assert sum((Counter(p['items']) for p in r['parcels']),Counter())==r['unit_counts']
    assert run(b'\xef\xbb\xbf'+example.replace(b'\n',b'\r\n'))==r
    assert run(shipment=2200)['shipment_excess']==0
    assert run(shipment=2199)['shipment_excess']==1
    assert 'unchecked' in run(options=[])
    assert 'STOP' in run(shipment=2199,options=[])
    assert 'Within shipment limit' in run(shipment=2201,options=[])
    assert run(h+b'001,16,1',16,0)['parcels'][0]['items']=={'001':16}
    three=h+b'TEA,3,600'
    split=run(three,shipment=2000)
    assert (split['weight_lower_bound'],split['minimum_parcels'],split['shipment_excess'])==(2,3,100)
    blocked=run(three,699,100)
    assert blocked['overweight']=={'TEA':1} and blocked['gross'] is None and not blocked['parcels']
    for limit,shipment,phrase,count in [(1100,2199,'Diagnostic only',2),(1100,None,'unchecked',2),
                                        (1100,2200,'Within shipment limit',2),(600,2300,'STOP',0)]:
        run(limit=limit,shipment=shipment,options=['--sheet',str(sheet)])
        s=sheet.read_text(encoding='utf-8')
        assert phrase in s and s.count('<article>')==count and '<script' not in s and 'https:' not in s
        run(options=['--sheet',str(sheet)],ok=False)
        assert sheet.read_text(encoding='utf-8')==s
        sheet.unlink()
    for bad in [h,b'',b'wrong',b'\xff',b'\x00',b'x'*8193,h+b'\n',h+b'"x,1,2',h+b'a,1',
                h+b'a,1,2,3',h+b'=x,1,2',h+b'<b>,1,2',h+b'a,1,2\na,2,2',h+b'a,17,1',
                h+b'a,16,1\nb,1,1',h+b'a,1,10000001',h+b'a,1,0',h+b'a,01,1',h+b'a,1,2.0',
                h+b'a,-1,2',h+b'a, 1,2',h+b'a,1,1e4']:
        run(bad,ok=False)
    for kwargs in [dict(limit=0),dict(limit=100),dict(tare=-1),dict(shipment=0),dict(limit='1.5'),
                   dict(options=['--sheet','x.txt']),dict(options=['--json','--sheet',str(sheet)])]:
        run(ok=False,**kwargs)
print('PASS',runs,'CLI checks')
