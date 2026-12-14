"""PIN Promise 1.0. Offline snapshot comparison for Indian shops."""
import csv
import json
import re
import sys
from pathlib import Path

MODES = ('prepaid','cod')


def snapshot(stream):
    reader = csv.reader(stream,strict=True)
    header = next(reader,[])
    if sorted(header) != ['cod','pin','prepaid']:
        raise ValueError('expected only pin,prepaid,cod')
    data = {}
    for i,values in enumerate(reader,2):
        if i>30001:
            raise ValueError("more than 30000 PIN rows")
        if len(values)!=3:
            raise ValueError(f'wrong field count at row {i}')
        row=dict(zip(header,values))
        pin=row['pin'].strip()
        if not re.fullmatch('[1-9][0-9]{5}',pin) or pin in data:
            raise ValueError(f'invalid or duplicate PIN at row {i}')
        flags=tuple(row[k].strip().lower() for k in MODES)
        if not set(flags)<= {'yes','no','?'}:
            raise ValueError(f'use yes, no or ? at row {i}')
        data[pin]=flags
    if not data:
        raise ValueError('no data rows')
    return data


def audit(shop, carriers):
    if not carriers:
        raise ValueError('supply at least one courier')
    missing=('?','?')
    for pin,offers in sorted(shop.items()):
        for i,mode in enumerate(MODES):
            flags=[c.get(pin,missing)[i] for c in carriers]
            yes=[j for j,f in enumerate(flags,1) if f=='yes']
            unknown=[j for j,f in enumerate(flags,1) if f=='?']
            if offers[i]=='?':
                status='shop unknown'
            elif offers[i]=='no':
                status='not offered'
            elif len(yes)>1:
                status='multiple listed'
            elif yes:
                status='one listed'
            elif unknown:
                status='unverified'
            else:
                status='all explicitly no'
            yield dict(pin=pin,mode=mode,offer=offers[i],status=status,
                       supporting_couriers=yes,unknown_couriers=unknown)


STATES = ('all explicitly no','unverified','shop unknown','one listed','multiple listed','not offered')
USAGE = 'python pin_promise.py (--demo | shop.csv A=first.csv [B=second.csv ...]) [--json]'
DEMO = [
    'pin,prepaid,cod\n500001,yes,yes\n500002,yes,yes\n500003,yes,?\n',
    'pin,prepaid,cod\n500001,yes,no\n500002,yes,no\n500003,no,no\n',
    'pin,prepaid,cod\n500001,yes,no\n500003,yes,yes\n'
]


def load(path):
    import io
    p = Path(path)
    if not p.is_file():
        raise ValueError('choose a regular file')
    with p.open('rb') as f:
        data = f.read(2*1024*1024+1)
    if len(data)>2*1024*1024:
        raise ValueError('file exceeds 2 MiB')
    return snapshot(io.StringIO(data.decode('utf-8-sig'),newline=''))


def inputs(args):
    import io
    if args == ['--demo']:
        shop,a,b = [snapshot(io.StringIO(s)) for s in DEMO]
        return shop, ['A','B'], [a,b]
    if not 2<=len(args)<=9 or args[0].startswith('-'):
        raise ValueError(USAGE)
    ids,paths = [],[args[0]]
    for token in args[1:]:
        label,sep,path = token.partition('=')
        label=label.upper()
        if not sep or not path or not re.fullmatch('[A-Z][A-Z0-9_]{0,15}',label):
            raise ValueError('give each courier a short code, for example A=courier.csv')
        if label in ids:
            raise ValueError('duplicate courier code')
        ids.append(label)
        paths.append(path)
    records=[]
    for i,path in enumerate(paths):
        tag = 'shop' if not i else 'courier '+str(i)
        try:
            if any(Path(path).samefile(other) for other in paths[:i]):
                raise ValueError('same file supplied twice')
            table=load(path)
        except (OSError,UnicodeError,csv.Error):
            raise ValueError(tag+' - check file access, UTF-8 and CSV quoting') from None
        except ValueError as exc:
            raise ValueError(tag+' - '+str(exc)) from None
        if table in records[1:]:
            raise ValueError(tag+' - repeated courier data, compare identical lists separately')
        records.append(table)
    return records[0],ids,records[1:]


def report(shop,ids,carriers):
    summary = {mode:dict.fromkeys(STATES,0) for mode in MODES}
    notes = ['Confirm distinct providers, same date, dispatch origin, parcel class and service level.',
             'Snapshot comparison only. Check live eligibility before accepting an order.']
    for label,c in zip(ids,carriers):
        missing=len(shop.keys()-c.keys())
        if missing:
            notes.append(f'{label} lacks {missing} shop PINs. Missing entries are unknown.')
        if c==shop:
            notes.append(f'{label} matches the shop exactly. Check that the input is independent.')
    unknowns=0
    rows=[]
    for row in audit(shop,carriers):
        summary[row['mode']][row['status']]+=1
        if row['unknown_couriers']:
            unknowns+=1
        for key in ('supporting_couriers','unknown_couriers'):
            row[key]=[ids[n-1] for n in row[key]]
        rows.append(row)
    if unknowns:
        notes.append(f'{unknowns} PIN and payment pairs have incomplete courier evidence.')
    return dict(shop_pins=len(shop),couriers=ids,notes=notes,summary=summary,rows=rows)


def render(data):
    print('PIN Promise |',data['shop_pins'],'shop PINs | couriers',', '.join(data['couriers']))
    for note in data['notes']:
        print('-',note)
    for mode,counts in data['summary'].items():
        print(mode.upper(), ' | '.join(f'{k}: {v}' for k,v in counts.items()))
    print('Review queue (up to 100 rows per group, use --json for every pair)')
    for state in STATES[:4]:
        items=[r for r in data['rows'] if r['status']==state]
        if not items:
            continue
        print(state.upper(),len(items))
        for r in items[:100]:
            print(r['pin'], r['mode'], '| yes', ','.join(r['supporting_couriers']) or '-',
                  '| unknown', ','.join(r['unknown_couriers']) or '-')
        if len(items)>100:
            print(len(items)-100,'more in JSON')


def main(args):
    if args in (['--help'],['-h']):
        print(USAGE)
        return 0
    raw=args[-1:]==['--json']
    try:
        data=report(*inputs(args[:-1] if raw else args))
    except ValueError as exc:
        print(str(exc),file=sys.stderr)
        return 2
    if raw:
        json.dump(data,sys.stdout)
        print()
    else:
        render(data)
    return 0


if __name__=='__main__':
    sys.exit(main(sys.argv[1:]))
