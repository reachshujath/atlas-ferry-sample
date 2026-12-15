"""Frame Reunion 1.0. Compare manifests from disconnected render nodes."""
import argparse, hashlib, json, os, stat
from pathlib import Path
from collections import defaultdict
import re

def ranges(numbers):
    runs = []
    for i in sorted(set(numbers)):
        if runs and runs[-1][1]+1==i:
            runs[-1][1]=i
        else:
            runs.append([i,i])
    return runs

def reconcile(reports,expected,job,first,last):
    if not all(type(n) is int for n in (first,last)) or not 0<=first<=last<=99999999 or last-first>=100000:
        raise ValueError('Use up to 100000 consecutive frames')
    if not 1<=len(expected)<=16 or not all(isinstance(x,str) and re.fullmatch('[A-Za-z0-9_-]{1,48}',x) for x in expected) or len(set(expected))!=len(expected):
        raise ValueError('Use distinct short node names')
    if not isinstance(job,str) or not job.strip():
        raise ValueError('Job required')
    seen=set()
    frames=defaultdict(list)
    for report in reports:
        name=report['node']
        if name in seen or name not in expected or report['job']!=job:
            raise ValueError('Wrong job, unexpected node or duplicate report')
        seen.add(name)
        used=set()
        for row in report['rows']:
            i,size,digest=row
            if type(i)!=int or not first<=i<=last or i in used:
                raise ValueError('Unexpected or duplicate frame')
            if size is None or size==0:
                if digest is not None or type(size)==bool or (size is not None and type(size)!=int):
                    raise ValueError('Invalid placeholder or unreadable frame')
            elif type(size)!=int or size<0 or not isinstance(digest,str) or not re.fullmatch('[a-f0-9]{64}',digest):
                raise ValueError('Invalid size or SHA-256')
            used.add(i)
            frames[i].append((name,size,digest))
    pending=sorted(set(expected)-seen)
    detail=[]
    recovery=[]
    for i in range(first,last+1):
        items=sorted(frames[i])
        unreadable=[name for name,size,h in items if size is None]
        empty=[name for name,size,h in items if size==0]
        candidates=[name for name,size,h in items if size]
        variants={(size,h) for name,size,h in items if size}
        if len(variants)>1:
            status='conflict'
        elif unreadable or pending:
            status='unknown'
        elif not candidates:
            status='empty' if empty else 'missing'
            recovery.append(i)
        else:
            status='identical' if len(candidates)>1 else 'single'
        detail.append(dict(frame=i,status=status,candidates=candidates,empty=empty,unreadable=unreadable))
    return dict(pending=pending,review=detail,recovery_ranges=ranges(recovery))


def token(value):
    if not isinstance(value,str) or not re.fullmatch('[A-Za-z0-9_-]{1,48}',value):
        raise ValueError('Use 1-48 letters, numbers, underscores or hyphens for names')
    return value


def validate(spec):
    if type(spec)!=list or len(spec)!=6:
        raise ValueError('Invalid settings')
    job, first, last, prefix, width, ext = spec
    token(job)
    if type(first)!=int or type(last)!=int or not 0<=first<=last<=99999999 or last-first>=100000:
        raise ValueError('Check inclusive range (up to 100000 frames)')
    if type(width)!=int or not 1<=width<=8 or last>=10**width:
        raise ValueError('Use exact digit width 1-8 covering the full range')
    if not isinstance(prefix,str) or not re.fullmatch('[A-Za-z0-9_. -]{0,96}',prefix):
        raise ValueError('Use a literal filename prefix, no folder or wildcard')
    if not isinstance(ext,str) or not re.fullmatch('[A-Za-z0-9]{1,8}',ext):
        raise ValueError('Use an extension without a dot')


def stamp(s):
    return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)


def inspect_file(path, budget):
    try:
        before=path.lstat()
        if not stat.S_ISREG(before.st_mode):
            return None,None
        if before.st_size>budget[0]:
            raise ValueError('Scan exceeds 256 GiB')
        digest=hashlib.sha256()
        with path.open('rb') as f:
            if stamp(before)!=stamp(os.fstat(f.fileno())):
                return None,None
            count=0
            while count<before.st_size:
                data=f.read(min(1048576,before.st_size-count))
                if not data:
                    return None,None
                budget[0]-=len(data)
                count+=len(data)
                digest.update(data)
            if f.read(1) or stamp(before)!=stamp(os.fstat(f.fileno())):
                return None,None
        if stamp(path.lstat())!=stamp(before):
            return None,None
        return count,digest.hexdigest() if count else None
    except OSError:
        return None,None


def scan(folder,spec):
    validate(spec)
    job,first,last,prefix,width,ext=spec
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError('Use a real, stationary directory')
    start=stamp(folder.stat())
    pattern=re.compile(re.escape(prefix)+r'([0-9]+)\.'+re.escape(ext),re.I|re.ASCII)
    rows=[]
    budget=[256*1024**3]
    with os.scandir(folder) as entries:
        for n,item in enumerate(entries,1):
            if n>200000:
                raise ValueError('Directory exceeds 200000 entries')
            m=pattern.fullmatch(item.name)
            if not m:
                continue
            digits=m.group(1)
            if len(digits)!=width or item.name!=prefix+digits+'.'+ext:
                raise ValueError('Mixed padding or case in sequence. Check prefix, width and extension.')
            i=int(digits)
            if first<=i<=last:
                rows.append([i,*inspect_file(Path(item.path),budget)])
    if stamp(folder.stat())!=start:
        raise ValueError('Directory changed during scan')
    if not rows:
        raise ValueError('No matching frames. Check directory and settings before proceeding.')
    return sorted(rows)


def checksum(payload):
    return hashlib.sha256(json.dumps(payload,separators=(',',':'),sort_keys=True).encode()).hexdigest()


def unique(pairs):
    obj=dict(pairs)
    if len(obj)!=len(pairs):
        raise ValueError('Duplicate JSON key')
    return obj


def load(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError('Use regular report files')
    with path.open('rb') as f:
        data=f.read(12*1024**2+1)
    if len(data)>12*1024**2:
        raise ValueError('Report exceeds 12 MiB')
    doc=json.loads(data.decode('utf-8'),object_pairs_hook=unique)
    if type(doc)!=dict or set(doc)!={'spec','node','rows','format','checksum'}:
        raise ValueError('Unexpected report format')
    if doc.pop('checksum')!=checksum(doc) or doc['format']!='FR1':
        raise ValueError('Damaged or incompatible report')
    validate(doc['spec'])
    token(doc['node'])
    rows=doc['rows']
    if type(rows)!=list or not 1<=len(rows)<=100000 or any(type(r)!=list or len(r)!=3 for r in rows):
        raise ValueError('Invalid inventory')
    doc['job']=doc['spec'][0]
    return doc


def compact(spans):
    return ', '.join(str(a) if a==b else f'{a}-{b}' for a,b in spans) or 'none'


def display(result):
    print('Job',result['spec'][0],'| frames',*result['spec'][1:3])
    print('Pending:',', '.join(result['pending']) or 'none')
    print('Review for rerender:',compact(result['recovery_ranges']))
    groups=defaultdict(list)
    for row in result['review']:
        label=row['status']
        for field in ('candidates','empty','unreadable'):
            if row[field]:
                label+=' | '+field+' '+','.join(row[field])
        groups[label].append(row['frame'])
    for label,frames in groups.items():
        print(label,':',compact(ranges(frames)))
    print('Check settings and images before rendering. No image quality checks.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    cmds=p.add_subparsers(dest='command',required=True)
    s=cmds.add_parser('scan',help='Create one small inventory on each machine')
    s.add_argument('folder',type=Path)
    s.add_argument('output',type=Path)
    s.add_argument('--node',required=True)
    s.add_argument('--job',required=True)
    s.add_argument('--first',type=int,required=True)
    s.add_argument('--last',type=int,required=True)
    s.add_argument('--prefix',default='')
    s.add_argument('--width',type=int,default=4)
    s.add_argument('--ext',default='png')
    merge=cmds.add_parser('merge',help='Review inventories together')
    merge.add_argument('--expect',required=True,help='All machine names separated by commas')
    merge.add_argument('files',nargs='+',type=Path)
    demo=cmds.add_parser('demo',help='Compare two synthetic machines')
    for sub in (merge,demo):
        sub.add_argument('--json',action='store_true')
    a=p.parse_args()
    try:
        if a.command=='scan':
            node=token(a.node)
            spec=[a.job,a.first,a.last,a.prefix,a.width,a.ext]
            if a.output.suffix.lower()!='.json' or a.output.parent.resolve()==a.folder.resolve():
                raise ValueError('Choose a fresh .json path outside the scanned folder')
            rows=scan(a.folder,spec)
            doc=dict(format='FR1',node=node,spec=spec,rows=rows)
            doc['checksum']=checksum(doc)
            with a.output.open('x',encoding='utf-8') as f:
                json.dump(doc,f,separators=(',',':'))
            print('Saved',len(rows),'entries for',node,'| unreadable',sum(r[1] is None for r in rows))
            return
        if a.command=='demo':
            spec=['bridge-v1',1,6,'shot_',4,'png']
            expected=['A','B']
            reports=[dict(job=spec[0],node='A',rows=[[1,3,'a'*64],[2,0,None],[4,7,'c'*64],[5,9,'d'*64]]),
                     dict(job=spec[0],node='B',rows=[[4,7,'c'*64],[5,9,'e'*64],[6,None,None]])]
        else:
            expected=a.expect.split(',')
            if len(a.files)>16:
                raise ValueError('Up to 16 reports')
            reports=[]
            total=0
            for path in a.files:
                report=load(path)
                total+=len(report['rows'])
                if total>250000:
                    raise ValueError('Up to 250000 entries combined')
                reports.append(report)
            spec=reports[0]['spec']
            if any(r['spec']!=spec for r in reports):
                raise ValueError('Different job, range or naming settings')
        result=reconcile(reports,expected,*spec[:3])
        result['spec']=spec
        if a.json:
            print(json.dumps(result))
        else:
            display(result)
    except (ValueError,OSError,RecursionError,RuntimeError) as exc:
        p.error(ascii(str(exc)))


if __name__=='__main__':
    main()
