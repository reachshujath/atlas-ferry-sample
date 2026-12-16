"""Review WooCommerce Categories cells against an approved list of paths."""
from collections import defaultdict
from unicodedata import normalize, category


def paths(cell):
    """The caller must already have decoded the outer CSV quoting."""
    if (not isinstance(cell,str) or not 1<=len(cell)<=4096
            or any(category(c) in ('Cc','Cs','Cf','Zl','Zp') for c in cell)):
        raise ValueError('Expected 1 to 4096 characters without controls')
    pieces=['']
    escape=False
    for c in cell:
        if escape:
            if c!=',':
                raise ValueError('Only literal commas may be escaped')
            pieces[-1]+=c
            escape=False
        elif c=='\\':
            escape=True
        elif c==',':
            pieces.append('')
        else:
            pieces[-1]+=c
    if escape or len(pieces)>40:
        raise ValueError('Trailing escape or too many assignments')
    result=[]
    for piece in pieces:
        parts=tuple(label.strip() for label in piece.split('>'))
        if len(parts)>12 or not all(1<=len(p)<=120 for p in parts):
            raise ValueError('Check empty labels, label length or depth')
        result.append(parts)
    return result


def key(parts):
    return tuple(' '.join(normalize('NFC',p).casefold().split()) for p in parts)


def cell_text(parts):
    return ' > '.join(p.replace(',',r'\,') for p in parts)


class Checklist:
    def __init__(self,reference):
        if not isinstance(reference,list) or not 1<=len(reference)<=5000:
            raise ValueError('Supply 1 to 5000 reference cells')
        known=set()
        for cell in reference:
            for p in paths(cell):
                for depth in range(1,len(p)+1):
                    known.add(p[:depth])
                if len(known)>20000:
                    raise ValueError('More than 20000 unique nodes')
        self.known=known
        self.full=defaultdict(list)
        self.leaf=defaultdict(list)
        for p in sorted(known):
            k=key(p)
            self.full[k].append(p)
            self.leaf[k[-1]].append(p)

    def check(self,cell):
        if isinstance(cell,str) and not cell.strip() and len(cell)<=4096 and cell.isprintable():
            return [{'status':'blank'}]
        result=[]
        seen=set()
        for p in paths(cell):
            k=key(p)
            match=self.full.get(k,[])
            same=self.leaf.get(k[-1],[])
            if p in seen:
                status='repeated'
            elif len(match)>1:
                status='ambiguous_spelling'
            elif p in self.known:
                status='exact'
            elif match:
                status='check_spelling'
            elif len(same)>1:
                status='ambiguous_leaf'
            elif same:
                status='check_parent'
            else:
                status='unlisted'
            candidates=match or same
            depth=next(i for i in range(len(p),-1,-1) if i==0 or p[:i] in self.known)
            result.append(dict(path=cell_text(p),status=status,known_levels=depth,
                               candidate_count=len(candidates),
                               examples=[cell_text(x) for x in candidates[:4]]))
            seen.add(p)
        return result


def records(path):
    import io, csv
    with open(path,'rb') as f:
        raw=f.read(4194305)
    if len(raw)>4194304 or b'\0' in raw:
        raise ValueError('Use files up to 4 MiB without null bytes')
    reader=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True)
    header=next(reader,[])
    if header.count('Categories')!=1 or sum(h.strip().casefold()=='categories' for h in header)!=1:
        raise ValueError('Use one Categories header with that exact spelling')
    col=header.index('Categories')
    if len(header)>256:
        raise ValueError('Too many columns')
    count=0
    for number,row in enumerate(reader,2):
        if number>5001 or len(row)!=len(header):
            raise ValueError(f'Check record {number} for extra commas, missing columns or over 5000 rows')
        count+=1
        yield number,row[col]
    if not count:
        raise ValueError('No data records')


def audit(reference,batch):
    from collections import Counter
    cells=[]
    skipped=0
    for n,cell in records(reference):
        if not cell.strip(' '):
            skipped+=1
            continue
        try:
            paths(cell)
        except ValueError as exc:
            raise ValueError(f'Reference record {n} — {exc}') from exc
        cells.append(cell)
    if not cells:
        raise ValueError('Reference contains no category evidence')
    book=Checklist(cells)
    counts=Counter()
    findings=[]
    total=joins=items=0
    for number,cell in records(batch):
        total+=1
        hints=[]
        try:
            checks=book.check(cell)
            if checks[0]['status']!='blank':
                parts=paths(cell)
                for left,right in zip(parts,parts[1:]):
                    if left+right in book.known:
                        hints.append(cell_text(left+right))
        except ValueError as exc:
            checks=[dict(status='invalid',reason=str(exc))]
        items+=len(checks)
        if items>10000:
            raise ValueError('Split this batch into smaller files (10000 checks maximum)')
        counts.update(x['status'] for x in checks)
        issues=[x for x in checks if x['status']!='exact']
        if issues or hints:
            joins+=len(hints)
            findings.append(dict(record=number,issues=issues,possible_joins=hints))
    return dict(reference_nodes=len(book.known),blank_reference_rows=skipped,records=total,
                review_records=len(findings),possible_joins=joins,counts=dict(counts),findings=findings)


def describe(r):
    yield f"Review {r['review_records']} of {r['records']} records | {r['reference_nodes']} reference nodes | {r['blank_reference_rows']} blank reference rows skipped"
    yield 'Checks: '+', '.join(f'{k} {v}' for k,v in sorted(r['counts'].items()))
    for row in r['findings']:
        yield f"Record {row['record']}"
        for entry in row['issues']:
            yield '  '+entry['status']+' '+entry.get('path',entry.get('reason',''))
            if entry.get('candidate_count'):
                yield f"    Compare ({entry['candidate_count']} total): "+' | '.join(entry['examples'])
        for hint in row['possible_joins']:
            yield '  Separate assignments intended? Also listed as a hierarchy: '+hint


if __name__=='__main__':
    import argparse, json, csv, sys
    parser=argparse.ArgumentParser(description='Check proposed WooCommerce category paths offline.')
    parser.add_argument('reference')
    parser.add_argument('proposed')
    parser.add_argument('--json',action='store_true')
    args=parser.parse_args()
    try:
        report=audit(args.reference,args.proposed)
    except (OSError,ValueError,csv.Error) as exc:
        parser.error(str(exc))
    sys.stdout.reconfigure(encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2) if args.json else '\n'.join(describe(report)))
