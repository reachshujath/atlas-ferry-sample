from gid_lens import inspect_gid,compose,LIMIT
starts=[1,101,500,70000]
# Expected destination corners in source order TL, TR, BR, BL.
expect=['0123','0321','3210','3012','1032','1230','2301','2103']
labels=['TL','TR','BR','BL']
checks=0
for flags in range(16):
    for gid in [0,1,100,101,499,500,69999,70000,LIMIT-1]:
        raw=(flags<<28)+gid
        for orient in ('orthogonal','isometric','hexagonal'):
            r=inspect_gid(raw,starts,orient)
            assert inspect_gid(r['signed'],starts,orient)==r
            assert r['gid']==gid and r['flag_nibble']==flags
            if gid:
                assert starts[r['index']]==max(s for s in starts if s<=gid)
                assert compose(starts,r['index'],r['local'],flags)==raw
            else:
                assert r['index'] is None and r['status']==('empty' if not flags else 'flagged_empty')
            if orient=='hexagonal':
                assert r['rotation_bits_degrees']==[0,120,60,180][flags%4] and r['corners'] is None
            else:
                assert [r['corners'][k] for k in labels]==[labels[int(i)] for i in expect[flags>>1]]
                assert r['unused_bit29']==bool(flags%2)
            checks+=1
assert inspect_gid(1610612908,starts,'orthogonal')['local']==71
bad=[(n,starts,'orthogonal') for n in [-2147483649,4294967296,True,1.2]]
bad+=[(1,s,'hexagonal') for s in [[],[0],[2],[1,1],[1,3,2],[1,LIMIT],[True],[1]*257]]
bad.append((0,starts,'other'))
invalid=[(starts,0,100,1),(starts,0,-1,0),(starts,1,1,16),(starts,-1,0,1),(starts,0,False,1)]
for fun,args in [(inspect_gid,v) for v in bad]+[(compose,v) for v in invalid]:
    try:fun(*args)
    except ValueError:pass
    else:raise AssertionError(args)
print('PASS',checks,'orientation/flag/boundary cases, forum value and',len(bad)+len(invalid),'rejects')

from gid_lens import explain
from pathlib import Path
import subprocess,sys,json
for n in range(16):
    r=explain((n<<28)+1,[1],'orthogonal')
    eq=r['equivalent']
    for name,target in r['corners'].items():
        x,y=int(name[1]=='R'),int(name[0]=='B')
        for _ in range(eq['clockwise_degrees']//90):
            x,y=1-y,x
        if eq['then_horizontal_mirror']:
            x=1-x
        assert 'TB'[y]+'LR'[x]==target
checks=0
def run(*args,starts='1,101,500',ok=True,human=False):
    global checks
    cmd=[sys.executable,str(Path(__file__).with_name('gid_lens.py')),'--starts',starts,*args]
    p=subprocess.run(cmd if human else cmd+['--json'],capture_output=True,text=True)
    checks+=1
    assert p.returncode==(0 if ok else 2) and 'Traceback' not in p.stderr,p.stderr
    if not ok:
        assert not p.stdout
        return
    return p.stdout if human else json.loads(p.stdout)
for n in range(16):
    result=run('--compose','1','71',str(n))
    assert result==run('--inspect',str(result['signed']))==run('--inspect',result['hex'])
    assert result['firstgid']==101 and result['local']==71 and result['gid']==172
assert run('--inspect','0')['status']=='empty'
assert run('--inspect','-2147483648')['status']=='flagged_empty'
assert '270 degrees clockwise' in run('--inspect','1610612908',human=True)
assert run('--inspect','0x30000001','--orientation','hexagonal')['rotation_bits_degrees']==180
assert 'Bit 29' in run('--inspect','0x10000001','--orientation','isometric',human=True)
assert run('--inspect','-1')['unsigned']==4294967295
assert run('--inspect','256',starts=','.join(map(str,range(1,257))))['index']==255
for bad in ['','2','1,1','1,,4','1,2,1','1,268435456','1,'*2000,'1,x','1,0']:
    run('--inspect','1',starts=bad,ok=False)
for bad in ['0x100000000','-2147483649','4294967296','1.0','-0x1','0b1','1_2','NaN']:
    run('--inspect',bad,ok=False)
for args in [[],['--compose','0','100','0'],['--compose','1','1','16'],['--compose','3','0','0'],
             ['--inspect','1','--orientation','staggered'],['--inspect','1','--compose','0','1','0']]:
    run(*args,ok=False)
print('PASS 64 corner checks and',checks,'CLI checks')
