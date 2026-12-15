from blank_impact import review,parse
from itertools import product
import csv
base=b'Handle,Title,Vendor,Body (HTML)\r\na,A,X,"first,\nsecond"\r\na,,,\r\nb,B,Y,B'
draft=b'\xef\xbb\xbfURL handle,Title,Description,Type\na,A, ,\na,,,\nb,B,,B\nc,C,,'
assert review(base,draft)==dict(omitted=['Vendor','Tags','SEO title','SEO description'],matched=2,
 flags=[(2,'a','Description','whitespace'),(2,'a','Type','baseline missing'),
        (4,'b','Description','blank'),(5,'c',None,'unmatched')])
for b in [b'',b'\xff',b'\0',b'Handle,Title\n',b'Handle,Title\na',b'Handle,Title\na,',
          b'Handle,Title\na,A\na,A',b'Handle,Title\na,A\nb,B\na,',b'Handle,Title\n x,T',
          b'Handle,Title,URL handle\nx,x,x',b'Handle,Title,vendor\nx,X,',
          b'Handle,Title\na,"A',base+b'\nb,,Z,',b'X'*4000001]:
    try: parse(b)
    except (ValueError,csv.Error):pass
    else:raise AssertionError()
def data(x,y):
    fields=[('Vendor',x),('Description',y)]
    return ('Handle,Title'+''.join(','+k for k,v in fields if v is not None)+'\na,A'+
            ''.join(','+v for k,v in fields if v is not None)).encode()
for a,b,c,d in product([None,'',' ','X','Y'],repeat=4):
    r=review(data(a,b),data(c,d))
    for k,old,new in [('Vendor',a,c),('Description',b,d)]:
        assert (k in r['omitted'])==(new is None)
        reasons=[x[3] for x in r['flags'] if x[2]==k]
        want=[]
        if new in ('',' ') and old not in ('',' '):
            want=['baseline missing' if old is None else 'blank' if new=='' else 'whitespace']
        assert reasons==want
print('PASS 625 field combinations, multiline/BOM/variant fixture and 14 rejects')

import json
import subprocess
import sys
import tempfile
from pathlib import Path

folder = Path(__file__).resolve().parent
runs = 0

def execute(a, b, status, *extra):
    global runs
    args = [sys.executable, "-B", str(folder/"blank_impact.py"), str(a), str(b), *extra]
    res = subprocess.run(args, text=True, capture_output=True, timeout=15)
    assert res.returncode == status, (status,res.stderr)
    assert "Traceback" not in res.stderr
    assert bool(res.stderr) == (status == 2)
    assert bool(res.stdout) == (status != 2)
    runs += 1
    return res.stdout

a, b = folder/"current.csv", folder/"proposed.csv"
source = a.read_bytes(), b.read_bytes()
demo = json.loads(execute(a,b,1,"--json"))
assert demo["counts"] == dict(blank=1,whitespace=1,unmatched=1,**{"baseline missing":1})
assert [x["record"] for x in demo["findings"]] == [2,4,4,5]
assert demo["matched"] == 2 and demo["omitted"] == ["Tags","SEO description"]
out=execute(a,b,1)
assert "North" not in out and "Handmade" not in out and "tea-set | Vendor | blank" in out
assert "Findings: 0" in execute(a,a,0)
assert source == (a.read_bytes(), b.read_bytes())
with tempfile.TemporaryDirectory() as name:
    p=Path(name)/"edited file.csv"
    execute(a,p,2)
    execute(name,a,2)
    for data in [b'\xff',b'xx\x00',b'Handle,Title\na,"oops',b'x'*4000001,
                 b'Handle,Title\na,A\na,B',b'Handle,Title\na,A,B',
                 b'Handle,Title,Vendor,Vendor\na,A,X,Y', b'Handle,Title\nX,B',
                 b'Handle,Title,Type\na,A,'+b'q'*140000,
                 b'Handle,Title\n'+b''.join(b'p%d,X\n'%i for i in range(20001))]:
        p.write_bytes(data)
        execute(a,p,2,"--json")
        execute(p,a,2)
    p.write_bytes(b'Handle,Title\n'+b''.join(b'p%d,X\n'%i for i in range(20000)))
    assert json.loads(execute(p,p,0,"--json"))["matched"] == 20000
    p.write_bytes(b'Handle,Title\nlinen,T')
    assert len(json.loads(execute(a,p,0,"--json"))["omitted"]) == 6
print("PASS",runs,"CLI checks including 20,000 products")
