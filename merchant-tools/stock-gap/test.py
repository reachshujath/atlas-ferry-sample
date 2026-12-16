from stock_gap import check
from itertools import product
n=0
for start,drop,low,out in product(range(11),range(1,13),range(9),range(6)):
    r=check(start,drop,low,out)
    warning=set(range(out+1,low+1))
    sizes=[x for x in range(1,start+1) if start>max(low,out) and start-x in warning]
    thresholds=[t for t in range(12) if start>t and start-drop in range(out+1,t+1)]
    assert r['entry_drop_range']==([min(sizes),max(sizes)] if sizes else None)
    assert r['threshold_range_for_this_drop']==([min(thresholds),max(thresholds)] if thresholds else None)
    assert (r['event']=='entered_low')==(drop in sizes)
    assert (r['event']=='skipped_low')==bool(warning and start>max(warning) and start-drop<=out)
    assert r['first_out_drop']==next(q for q in range(start+1) if start-q<=out)
    assert r['warning_band_width']==len(warning)
    n+=1
assert check(8,8,3,0)['event']=='skipped_low'
assert check(8,7,3,0)['entry_drop_range']==[5,7]
assert check(8,7,3,0,0,9)['event']=='still_above'
assert check(8,8,3,0,0,9)['event']=='no_low_band'
assert check(8,7,3,0,None,5)['threshold_source']=='parent'
assert check(8,7,3,0,4,'?')['low']==4
assert check(8,7,3,0,'?',6)['event']=='unknown_threshold'
assert check(8,7,3,0,None,'?')['low'] is None
assert check(2,3,4,1)['event']=='low_to_out'
assert check(2,1,4,0)['event']=='already_low'
assert check(2,3,4,2)['event']=='already_out'
assert check(1000000,1000000,999999,0)['entry_drop_range']==[1,999999]
bad=[(1,0,1,0),(True,1,2,0),(1,1,2,-1),(1,-3,2,0),(1,1,0,0,-2),(1,1,2,1,None,False),
     (2,1,1,1,1.5),(1,1,2,1,'0'),(12,1,None,0),(1000001,1,2,1),(1,1,2,3,None,'')]
for args in bad:
    try:check(*args)
    except ValueError:pass
    else:raise AssertionError(args)
print('PASS',n,'range comparisons, 12 targeted and',len(bad),'rejects')

from pathlib import Path
import json,sys,subprocess,tempfile
base=Path(__file__).resolve().parent
demo=(base/'scenarios.csv').read_bytes()
h=demo.splitlines()[0]+b'\n'
runs=0
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/'records.csv'
    def run(data=demo,store=3,out=0,human=False,ok=True):
        global runs
        runs+=1
        f.write_bytes(data)
        args=[sys.executable,str(base/'stock_gap.py'),str(f),'--store-low',str(store),'--out',str(out)]
        p=subprocess.run(args if human else args+['--json'],capture_output=True,text=True)
        assert p.returncode==(0 if ok else 2) and 'Traceback' not in p.stderr,p
        if not ok:
            assert not p.stdout
            return
        return p.stdout if human else json.loads(p.stdout)
    r=run()
    assert r['scenarios']==9 and r['empty_bands']==1 and r['counts']['entered_low']==2
    assert [row['event'] for row in r['results']]==['still_above','entered_low','skipped_low',
        'entered_low','unknown_threshold','no_low_band','already_low','low_to_out','already_out']
    assert run(b'\xef\xbb\xbf'+demo.replace(b'\n',b'\r\n'))==r
    assert run(out=3)['results'][1]['event']=='no_low_band'
    assert run(h+b'001,8,1,7,?')['results'][0]['scenario']=='001'
    assert run(h+b'x,8,1,7,?')['results'][0]['threshold_source']=='item'
    assert run(h+b'x,8,1,-,?')['results'][0]['entry_drop_range'] is None
    assert run(h+b'x,8,1,-,?',human=True).find('Entry drops unknown')>=0
    assert 'Drops that enter low: 5 to 7' in run(human=True)
    assert 'thresholds for entry on this drop: 7' in run(h+b'A,8,1,-,-',human=True)
    assert run(h+b'x,0,1000000,-,-')['results'][0]['after']==-1000000
    big=h+b''.join(f'{i},8,1,-,-\n'.encode() for i in range(2000))
    assert run(big)['scenarios']==2000
    for data in [b'',b'\xff',b'\0',b'x'*131073,h,h+b'\n',h+b'"A,1,2,-,-',b'bad',
                 demo+b'small,1,1,-,-',big+b'x,1,1,-,-',h+b'A,1,2,-',h+b'A,1,2,-,-,x',
                 h+b'=A,1,2,-,-',h+b',1,2,-,-',h+b'a'*49+b',1,2,-,-',h+b'a,1,0,-,-',
                 h+b'a,?,2,-,-',h+b'a,1,1,,4',h+b'a,1,1,4,',h+b'a,1,1,4,-1']:
        run(data,ok=False)
    for v in ['-1','01','1.2','1e3','1000001',' 1','?','']:
        run(store=v,ok=False)
        run(out=v,ok=False)
print('PASS',runs,'CLI checks')
