from category_paths import Checklist, paths, cell_text
from random import Random

c=Checklist(['Clothing > Kids > Socks, Home > Socks',r'Art\, paper > Café','Posts > New  Stock','ABC, abc'])
assert [v['status'] for v in c.check('Home > Socks, Socks, Home > Socks, Home > Other, Clothing, Kids')]==[
    'exact','ambiguous_leaf','repeated','unlisted','exact','check_parent']
assert c.check('Home > Other')[0]['known_levels']==1
assert c.check('Socks')[0]['candidate_count']==2
assert c.check(r'Art\, paper > CAFE'+'\u0301')[0]['examples']==[r'Art\, paper > Café']
assert c.check('Posts > new stock')[0]['status']=='check_spelling'
assert c.check('ABC')[0]['status']=='ambiguous_spelling'
assert c.check('   ')==c.check('')==[{'status':'blank'}]
assert c.check('Home > Socks')[0]['candidate_count']==1
large=Checklist([f'{n} > Common' for n in range(5000)])
item=large.check('Common')[0]
assert item['candidate_count']==5000 and len(item['examples'])==4
bad=['>x','x >','x>>y',',a','a,','a,,b','a\\b','a\\','\n','\0','\u202eabc','x'*121,
     'a>'*12+'z','x,'*40+'a',' '*4097,{},None]
for x in bad:
    try:c.check(x)
    except ValueError:pass
    else:raise AssertionError(x)
rng=Random(117)
labels=['Kids','Home','Décor','A, B','Blue','Socks','Warm','Cold']
for _ in range(600):
    data=[tuple(rng.choices(labels,k=rng.randint(1,4))) for i in range(12)]
    encoded=', '.join(map(cell_text,data))
    assert paths(encoded)==data
    ref=set()
    for x in data:
        while x:
            ref.add(x)
            x=x[:-1]
    check=Checklist([encoded])
    target=tuple(rng.choices(labels+['Unknown'],k=rng.randint(1,4)))
    candidates=[x for x in ref if x[-1]==target[-1]]
    r=check.check(cell_text(target))[0]
    expected='exact' if target in ref else ('unlisted' if not candidates else
             'check_parent' if len(candidates)==1 else 'ambiguous_leaf')
    assert r['status']==expected
    assert r['candidate_count']==(1 if target in ref else len(candidates))
    assert r['known_levels']==max([0]+[len(x) for x in ref if target[:len(x)]==x])
print('PASS 600 round trips and reference comparisons, 5000-parent ambiguity, targeted checks and',len(bad),'rejects')

import subprocess, sys, tempfile, json
from pathlib import Path
root=Path(__file__).resolve().parent
ref=(root/'approved.csv').read_bytes()
batch=(root/'proposed.csv').read_bytes()
h=b'Categories\n'
runs=0
with tempfile.TemporaryDirectory() as d:
    a,b=Path(d)/'a.csv',Path(d)/'b.csv'
    def run(source=ref,data=batch,human=False,ok=True):
        global runs
        runs+=1
        a.write_bytes(source)
        b.write_bytes(data)
        args=[sys.executable,str(root/'category_paths.py'),str(a),str(b)]
        res=subprocess.run(args if human else args+['--json'],capture_output=True,encoding='utf-8')
        assert res.returncode==(0 if ok else 2) and 'Traceback' not in res.stderr,res
        if not ok:
            assert not res.stdout
            return
        return res.stdout if human else json.loads(res.stdout)
    r=run()
    assert r['records']==9 and r['review_records']==8
    assert r['findings'][1]==dict(record=4,issues=[],possible_joins=['Gift Boxes > Cards'])
    assert r['counts']==dict(exact=4,check_parent=1,ambiguous_leaf=1,unlisted=1,repeated=1,
                              blank=1,invalid=1,check_spelling=1)
    assert r['findings'][2]['issues'][0]['examples']==[r'Art\, Paper > Pens']
    assert run(b'\xef\xbb\xbf'+ref,batch.replace(b'\n',b'\r\n'))==r
    assert 'Gift Boxes > Cards' in run(human=True)
    assert 'SECRET' not in str(run(data=b'Categories,Other\nMissing,"SECRET\nPRIVATE"\n'))
    assert run(data=h+b'Kids')['review_records']==0
    assert run(h+b'""\nA',h+b'A')['blank_reference_rows']==1
    assert run(data=h+b'Kids\n'*5000)['records']==5000
    assert run(data=h+b'Kids\nx\\q\nAdults')['findings'][0]['record']==3
    for invalid in [b'',b'\xff',b'\0',h,h+b'"abc',h+b'X,Y',b'Categories, categories\nA,B',
                    b'Categories,Categories\nA,B',b'Category\nA',h+b'A\n'*5001,b'x'*4194305,
                    b'Other,'*256+h+b'x,'*256+b'A']:
        run(source=invalid,ok=False)
        run(data=invalid,ok=False)
    for invalid in [b'A>>B',b'""',b'  ',b'A\\q',b'x'*121]:
        run(source=h+invalid,ok=False)
    run(data=h+b'"A,B,C"\n'*3334,ok=False)
print('PASS',runs,'CLI checks')
