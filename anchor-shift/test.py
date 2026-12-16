from anchor_shift import convert,POINTS
from itertools import product
import cmath,math,random,subprocess,sys,tempfile,json
from pathlib import Path

rng=random.Random(42)
checks=0
for a,b,d in product(POINTS,POINTS,[0,45,90,180,-90,270,360,-28.3,711.125]):
    x,y,w,h=rng.uniform(-500,500),rng.uniform(-500,500),rng.uniform(1,70),rng.uniform(1,100)
    r=convert(x,y,w,h,d,a,b)
    origin=complex(x,y)
    def offset(key):
        u,v=POINTS[key]
        return complex(u*w,v*h)*cmath.exp(1j*math.radians(d))
    expected=origin-offset(a)+offset(b)
    assert abs(complex(*r['position'])-expected)<1e-8
    back=convert(*r['position'],w,h,d,b,a)
    assert abs(complex(*back['position'])-origin)<1e-8
    for k,q,t in zip(['topleft','topright','bottomright','bottomleft'],r['corners'],back['corners']):
        assert abs(complex(*q)-complex(*t))<1e-8
        assert abs(complex(*q)-(origin-offset(a)+offset(k)))<1e-8
        l,u,rt,bot=r['bounds']
        assert l<=q[0]<=rt and u<=q[1]<=bot
    checks+=1
print('PASS',checks,'complex-plane comparisons, reverse shifts, corners and bounds')
root=Path(__file__).resolve().parent
demo=(root/'objects.csv').read_bytes()
header=demo.splitlines()[0]+b'\n'
runs=0
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/'test.csv'
    def run(data=demo,target='center',human=False,ok=True):
        global runs
        runs+=1
        f.write_bytes(data)
        cmd=[sys.executable,str(root/'anchor_shift.py'),str(f),'--target',target]
        p=subprocess.run(cmd if human else cmd+['--json'],capture_output=True,text=True)
        assert p.returncode==(0 if ok else 2) and 'Traceback' not in p.stderr,p
        if ok:return p.stdout if human else json.loads(p.stdout)
        assert not p.stdout
    r=run()
    assert r['door']['position']==[116,56] and r['turned']['position']==[124,96]
    assert r['turned']['bounds']==[100,80,148,112]
    assert run(target='bottomleft')['door']['delta']==[0,0]
    assert run(b'\xef\xbb\xbf'+demo.replace(b'\n',b'\r\n'))==r
    assert '124.0, 96.0' in run(human=True)
    big=header+b''.join(f'{i},0,0,1,1,0,center\n'.encode() for i in range(1000))
    assert len(run(big))==1000
    run(target='unknown',ok=False)
    for raw in [b'',header,b'\x00',b'\xff',b'x'*131073,header+b'"oops',header+b'\n',demo+demo.splitlines()[1],
                big+b'extra,0,0,1,1,0,center',header+b'a,0,0,1,1,0',header+b'a,0,0,1,1,0,north',
                header+b'=a,0,0,1,1,0,top',header+b'a,0,0,1,-1,0,top']:
        run(raw,ok=False)
    for w in [b'NaN',b'0',b'1e3',b'inf',b'',b'100000001',b'-0.1',b'1.000000001']:
        run(header+b'Q,0,0,'+w+b',3,0,top',ok=False)
print('PASS',runs,'CLI cases')
