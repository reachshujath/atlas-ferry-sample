import itertools,random,collections
from coupon_range import explain
rng=random.Random(381)
for _ in range(500):
    lines=[(str(i),rng.randint(1,12),rng.randint(1,3)) for i in range(rng.randint(1,6))]
    limit=rng.randint(1,10)
    observed=rng.randint(0,100)
    out=explain(lines,limit,observed)
    count=min(limit,sum(q for _,_,q in lines))
    expected=collections.Counter(sum(n*p for n,(_,p,q) in zip(ns,lines))
               for ns in itertools.product(*(range(q+1) for _,_,q in lines)) if sum(ns)==count)
    assert out['units']==count and out['possible_totals']==len(expected)
    for key,amount in [('cheapest',min(expected)),('costliest',max(expected)),
                       ('match',observed if observed in expected else None),
                       ('below',max((n for n in expected if n<observed),default=None)),
                       ('above',min((n for n in expected if n>observed),default=None))]:
        data=out[key]
        if amount is None:
            assert data is None
            continue
        assert data['discount']==amount and data['allocations']==expected[amount]
        d=data['example']
        assert sum(d.values())==count and all(0<=d.get(k,0)<=q for k,p,q in lines)
        assert sum(p*d.get(k,0) for k,p,q in lines)==amount
one=[('A',100,1)]
for args in [(one,0,1),(one,True,100),(one,21,100),(one,1,-1),(one,1,1.5),([],1,1),
             (one*2,1,1),([('A',0,1)],1,1),([('B',1,0)],1,1),([('A B',1,1)],1,1),
             ([(str(i),2**i,1) for i in range(24)],12,1)]:
    try: explain(*args)
    except ValueError: pass
    else: raise AssertionError(args)
assert explain([('A',100,10000),('B',100,10000)],20,2000)['match']['allocations']==21
assert explain([('A',300,1),('B',700,1)],1,500)['match'] is None
print('PASS 500 exhaustive comparisons, 11 rejects, tie and gap')

import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
base = Path(__file__).resolve().parent
checks = 0
with TemporaryDirectory() as d:
    file = Path(d) / 'cart.csv'
    header = b'code,unit_price,quantity\n'
    sample = (base / 'cart.csv').read_bytes()
    def run(data=sample, observed='24', limit='2', extra=(), ok=True):
        global checks
        file.write_bytes(data)
        p = subprocess.run([sys.executable, str(base / 'coupon_range.py'), str(file),
                            '--observed', observed, '--limit', limit, *extra],
                           capture_output=True, text=True)
        assert p.returncode == (0 if ok else 2) and 'Traceback' not in p.stderr, p
        checks += 1
        if not ok:
            assert not p.stdout
        elif '--json' in extra:
            return json.loads(p.stdout)
        return p.stdout
    j = ['--json']
    assert 'ambiguous' in run()
    assert run(extra=j)['match']['allocations']==2
    assert run(observed='22',extra=j)['above']['discount']==2400
    assert run(observed='22',extra=j)['below']['discount']==2050
    assert run(observed='20.50',extra=j)['cheapest_compatible']
    assert 'exceeds' in run(observed='27.5')
    assert 'unexplained' in run(observed='0')
    assert run(limit='20',extra=j)['units']==4
    for digits in range(4):
        value = '9' + ('.' + '1'*digits if digits else '')
        data = b'\xef\xbb\xbf'+header+f'001,{value},1\r\n'.encode()
        r = run(data,value,extra=['--currency','INR','--digits',str(digits),*j])
        assert r['match']['amount']=='INR '+value and r['match']['example']=={'001':1}
    for bad in [b'',header,b'incorrect\n',header+b'A,1,0',header+b'A,1,1\nA,2,2',
                header+b'A,1,1,2',header+b'A,1.001,1',header+b'A,0,1',b'\x00',b'\xff',
                b'x'*8193,header+b'"abc,1,2',header+b'=X,1,1',header+b'A,1,10001',
                header+b''.join(f'{n},1,1\n'.encode() for n in range(31))]:
        run(bad,ok=False)
    for bad in ['1e2','1.234','-2','1,000','nan','1000000001']:
        run(observed=bad,ok=False)
    for extra in [['--digits','4'],['--currency','US'],['--digits','0']]:
        run(extra=extra,ok=False)
    assert run(header+b'A,10000000,10000','200000000','20',j)['match']['discount']==20000000000
print('PASS',checks,'CLI checks')
