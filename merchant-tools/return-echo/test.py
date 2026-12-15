from return_echo import reconcile
from itertools import product
key = ('R1','001')
def row(i,k,q=0,l=''):
    return (str(i), *key, l, k, q)
ends=[row('a','approved_end'),row('p','posted_end')]
for a,b,c,d in product(range(6), repeat=4):
    rows=[row(i,k,q,l) for i,(k,q,l) in enumerate([
        ('approved',a,'A'),('approved',b,'B'),('posted',c,'A'),('posted',d,'B')]) if q]
    r=reconcile(rows+ends)[0]
    assert r['over']==max(c+d-a-b,0) and r['short']==max(a+b-c-d,0)
    assert r['paired']==min(c+d,a+b)-min(c,a)-min(d,b)
    assert (r['status']=='balanced')==((a,b)==(c,d))
    for marker in ends:
        partial=reconcile([marker]+rows)[0]
        assert partial['status']=='incomplete' and partial['over'] is None
credit=row(1,'posted',1,'A')
batch=[credit,row(2,'posted',1,'A'),row(3,'approved',1,'A')]+ends
assert reconcile(batch)[0]['over']==1
assert reconcile(batch)==reconcile(batch[::-1])
assert len(reconcile(batch+[('x','R2','001','A','approved',1),('y','R1','002','B','posted',1)]))==3
bad=[[],[credit,credit],ends+[row(5,'approved_end')],[row(7,'posted_end',1)],
     [row(8,'other')],[row(9,'posted',True,'A')],[row(1,'approved',-1,'A')],
     [row(1,'posted',1)],[row(1,'posted',0,'A')],[('x',)],[credit]*20001,
     [row('bad id','posted',1,'A')],[row(7,'approved_end',0,'A')]]
for case in bad:
    try: reconcile(case)
    except ValueError: pass
    else: raise AssertionError(case[:1])
print('PASS 1296 closed, 2592 incomplete, split credits, order, isolation and 13 rejects')

import tempfile, sys, subprocess, json
from pathlib import Path
folder=Path(__file__).resolve().parent
sample=(folder/'returns.csv').read_bytes()
head=sample.splitlines()[0]+b'\n'
checks=0
with tempfile.TemporaryDirectory() as d:
    path=Path(d)/'returns.csv'
    def run(data=sample,args=('--json',),valid=True):
        global checks
        path.write_bytes(data)
        p=subprocess.run([sys.executable,str(folder/'return_echo.py'),str(path),*args],
                         capture_output=True,text=True)
        assert p.returncode==(0 if valid else 2) and 'Traceback' not in p.stderr,p.stderr
        checks+=1
        if not valid:
            assert not p.stdout
        elif '--json' in args:
            return json.loads(p.stdout)
        return p.stdout
    res=run()
    assert res['counts']==dict(review=3,incomplete=1,balanced=1)
    a,b,c,d,e=res['items']
    assert a['paired']==2 and a['difference']=={'North':-2,'South':2} and a['sku']=='001'
    assert b['events']['West']==['a2','p2','p3'] and b['over']==1
    assert c['difference'] is None and c['missing']==['posted_end']
    assert d['status']=='balanced' and e['short']==1
    assert run(b'\xef\xbb\xbf'+sample.replace(b'\n',b'\r\n'))==res
    assert run(head+b'\n'.join(reversed(sample.splitlines()[1:])))==res
    assert 'R04' not in run(args=['--exceptions'])
    assert 'posted ?' in run(args=[])
    assert run(head+b'x,R,A,,posted_end,0\ny,R,A,,approved_end,0')['items'][0]['status']=='balanced'
    for bad in [b'',head,b'x\n',head+b'\x00',head+b'\xff',head+b'"unterminated',sample+sample,
                head+b'\n',b'x'*5000001,head+b'E,R,A,L,posted,2,3',sample+sample.splitlines()[1],
                head+b'E,R,A,L,posted,1\n'*20001]:
        run(bad,valid=False)
    for v in ['-1','1.0','0','001','1e3','1000001',' 1','１２','']:
        run(head+b'E,R,A,L,posted,'+v.encode(),valid=False)
    run(args=['--exceptions','--json'],valid=False)
    big=head+b''.join(f'{i},R,A,L,posted,1000000\n'.encode() for i in range(19998))
    big+=b'a,R,A,,posted_end,0\nb,R,A,,approved_end,0'
    assert run(big)['items'][0]['over']==19998000000
print('PASS',checks,'CLI checks')
