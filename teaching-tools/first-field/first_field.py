"""First Field 1.0. Offline comparison of two prepared plain-text note tables."""
import argparse, csv, io, json, re
from collections import Counter
from collections import defaultdict
from unicodedata import normalize


def group(rows, by_deck):
    index=defaultdict(list)
    near=defaultdict(set)
    for n, row in enumerate(rows,1):
        if len(row)!=4 or any(type(x)!=str or '\x00' in x for x in row):
            raise ValueError(f'Bad record {n}')
        kind, deck, front, back = row
        if any(not v.strip() for v in row[:3]):
            raise ValueError(f'Blank type, deck or key in record {n}')
        if kind!=kind.strip() or deck!=deck.strip():
            raise ValueError(f'Check spacing in type or deck in record {n}')
        key=(kind,deck if by_deck else '',front)
        index[key].append((n,back,deck))
        near[key[:2]+(normalize('NFC',front.strip().casefold()),)].add(front)
    return index,near


def inspect_notes(existing,incoming,by_deck=False):
    if type(by_deck)!=bool or not existing or not incoming:
        raise ValueError('Provide both comparison tables and a valid scope')
    old,prior=group(existing,by_deck)
    new,next_keys=group(incoming,by_deck)
    out=[]
    for key, batch in new.items():
        found=old.get(key,[])
        kind,deck,front=key
        soft=kind,deck,normalize('NFC',front.strip().casefold())
        similar=(len(next_keys[soft])>1 or len(prior[soft])>int(front in prior[soft]))
        if len(batch)>1 or len(found)>1:
            status='ambiguous'
        elif not found:
            status='no_exact_match'
        elif found[0][1]==batch[0][1]:
            status='same_back'
        elif not batch[0][1].strip():
            status='blank_replacement'
        else:
            status='changed_back'
        out.append(dict(incoming=[v[0] for v in batch],existing=[v[0] for v in found],
                        status=status,similar_spelling=similar,
                        cross_deck=bool(found) and len({v[2] for v in found+batch})>1,
                        blank_incoming=any(not x[1].strip() for x in batch)))
    return out


HEADER = ['type','deck','front','back']
CURRENT = """type,deck,front,back
Basic,French,cat,chat
Basic,French,red,rouge
Basic,French,sun,soleil
Basic,French,tree,arbre
"""
PROPOSED = """type,deck,front,back
Basic,Spanish,cat,gato
Basic,French,red,
Basic,French,Sun,soleil
Basic,French,tree,arbre
Basic,French,book,livre
Basic,French,book,ouvrage
"""


def parse(text, delimiter=','):
    source=csv.reader(io.StringIO(text,newline=''),delimiter=delimiter,strict=True)
    if next(source,None)!=HEADER:
        raise ValueError('Use the header type,deck,front,back in that order')
    rows=[]
    for n,row in enumerate(source,1):
        if n>25000:
            raise ValueError('Limit 25000 data records per file')
        if len(row)!=4 or any(len(v)>8192 or '\x00' in v for v in row):
            raise ValueError(f'Check column count, size and control characters at record {n}')
        if any(re.search(r'<[/!a-zA-Z][^>]*>|\[sound:|\{\{c[0-9]+::',v,re.I) for v in row[2:]):
            raise ValueError(f'Use plain text without HTML, media or cloze markup at record {n}')
        if any(not v.isprintable() for v in row[:2]):
            raise ValueError(f'Check type or deck at record {n}')
        rows.append(row)
    if not rows:
        raise ValueError('No data records')
    group(rows,False)
    return rows


def read_table(path, label, delimiter):
    try:
        with open(path,'rb') as f:
            data=f.read(4194305)
        if len(data)>4194304:
            raise ValueError('File exceeds 4 MiB')
        return parse(data.decode('utf-8-sig'),delimiter)
    except (OSError,UnicodeError,csv.Error,OverflowError):
        raise ValueError(f'{label} file: check file access, UTF-8 encoding and quoting') from None
    except ValueError as exc:
        raise ValueError(f'{label} file: {exc}') from None


def compare(existing,incoming):
    report=dict(current_records=len(existing),incoming_records=len(incoming))
    scoped=[]
    for mode in ('type_only','type_and_deck'):
        matches=inspect_notes(existing,incoming,mode=='type_and_deck')
        counts=Counter()
        flags=Counter()
        signatures={}
        for m in matches:
            n=len(m['incoming'])
            counts[m['status']]+=n
            for flag in ('blank_incoming','similar_spelling','cross_deck'):
                if m[flag]:
                    flags[flag]+=n
            sig=(m['incoming'][0],len(m['incoming']),len(m['existing']),m['status'],m['similar_spelling'])
            for i in m['incoming']:
                signatures[i]=sig
        scoped.append(signatures)
        report[mode]=dict(records_by_status=dict(counts),records_in_flagged_groups=dict(flags),groups=matches)
    report['scope_sensitive']=[i for i in range(1,len(incoming)+1) if scoped[0][i]!=scoped[1][i]]
    return report


def numbers(ns):
    return ','.join(map(str,ns)) or '-'


def render(report):
    print('First Field | data records, starting at 1 after the header')
    print('Current',report['current_records'],'| Incoming',report['incoming_records'])
    print('Scope-sensitive incoming records:',numbers(report['scope_sensitive']))
    for mode,title in [('type_only','Type only'),('type_and_deck','Type and deck')]:
        block=report[mode]
        print('\n'+title+' | incoming record counts')
        print('  '.join(f'{k}={v}' for k,v in sorted(block['records_by_status'].items())))
        print('Incoming | Current | Comparison | Flags')
        for m in block['groups']:
            flags=[k for k in ('blank_incoming','cross_deck','similar_spelling') if m[k]]
            print(numbers(m['incoming']),numbers(m['existing']),m['status'],','.join(flags) or '-',sep=' | ')
    print('\nReview copies and check the import settings. No collection was opened.')


def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('tables',nargs='*',help='Current then incoming CSV')
    parser.add_argument('--tsv',action='store_true',help='Tab separators in both tables')
    parser.add_argument('--json',action='store_true',help='Print JSON instead of a table')
    parser.add_argument('--demo',action='store_true',help='Compare built-in examples')
    args=parser.parse_args()
    if args.demo:
        if args.tables or args.tsv:
            parser.error('Use --demo by itself or with --json')
        current,new=parse(CURRENT),parse(PROPOSED)
    else:
        if len(args.tables)!=2:
            parser.error('Supply a current table followed by an incoming table')
        sep='\t' if args.tsv else ','
        try:
            current=read_table(args.tables[0],'Current',sep)
            new=read_table(args.tables[1],'Incoming',sep)
        except ValueError as exc:
            parser.error(str(exc))
    result=compare(current,new)
    if args.json:
        print(json.dumps(result))
    else:
        render(result)


if __name__=='__main__':
    main()
