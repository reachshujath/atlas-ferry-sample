"""Compare approved return destinations with recorded positive inventory credits."""
import re
from collections import defaultdict


def reconcile(rows):
    # Rows are (unique event, return, sku, location, kind, units).
    # Explicit closed markers attest completeness for one return/SKU and side.
    if not isinstance(rows, list) or not 1 <= len(rows) <= 20000:
        raise ValueError('Expected 1 to 20000 records')
    seen = set()
    groups = defaultdict(lambda: [defaultdict(int), defaultdict(int), set()])
    for i, row in enumerate(rows, 1):
        if not isinstance(row, (list, tuple)) or len(row) != 6:
            raise ValueError(f'Bad record {i}')
        event, rid, sku, location, kind, qty = row
        if not all(isinstance(s, str) and re.fullmatch('[A-Za-z0-9_.-]{1,48}', s)
                   for s in (event,rid,sku)) or event in seen:
            raise ValueError(f'Invalid or repeated ID at record {i}')
        seen.add(event)
        if type(qty) is not int or kind not in ('approved','posted','approved_end','posted_end'):
            raise ValueError(f'Invalid kind or quantity at record {i}')
        approved, posted, closed = groups[rid,sku]
        if kind.endswith('_end'):
            if location != '' or qty != 0 or kind in closed:
                raise ValueError(f'Invalid completeness marker at record {i}')
            closed.add(kind)
        else:
            if not (isinstance(location,str) and re.fullmatch('[A-Za-z0-9_.-]{1,48}',location)
                    and 1 <= qty <= 1000000):
                raise ValueError(f'Bad location or units at record {i}')
            (approved if kind=='approved' else posted)[location] += qty
    result = []
    for (rid,sku),(a,p,c) in sorted(groups.items()):
        missing = sorted({'approved_end','posted_end'}-c)
        item = dict(return_id=rid,sku=sku,approved=dict(a),posted=dict(p),missing=missing)
        result.append(item)
        if missing:
            item.update(status='incomplete',difference=None,over=None,short=None,paired=None)
            continue
        delta = {k:p.get(k,0)-a.get(k,0) for k in sorted(a.keys() | p.keys())}
        over = sum(v for v in delta.values() if v>0)
        short = -sum(v for v in delta.values() if v<0)
        paired = min(over,short)
        item.update(status='review' if over or short else 'balanced',difference=delta,
                    paired=paired,over=over-paired,short=short-paired)
    return result


def load_csv(path):
    import csv
    import io
    with open(path, 'rb') as stream:
        data = stream.read(5000001)
    if len(data) > 5000000 or b'\0' in data:
        raise ValueError('Expected up to 5 MB without NUL characters')
    source = csv.reader(io.StringIO(data.decode('utf-8-sig'), newline=''), strict=True)
    if next(source, None) != ['event','return_id','sku','location','kind','units']:
        raise ValueError('Expected event,return_id,sku,location,kind,units')
    rows = []
    for record in source:
        if len(rows) == 20000:
            raise ValueError('More than 20000 records')
        if len(record) != 6 or not re.fullmatch('0|[1-9][0-9]{0,6}', record[-1]):
            raise ValueError(f'Check columns and integer units near line {source.line_num}')
        rows.append((*record[:5], int(record[-1])))
    return rows


def report(rows):
    items = reconcile(rows)
    events = defaultdict(list)
    for event, rid, sku, location, kind, units in rows:
        if units:
            events[rid, sku, location].append(event)
    counts = dict(review=0, incomplete=0, balanced=0)
    for item in items:
        counts[item['status']] += 1
        item['events'] = {loc:sorted(events[item['return_id'],item['sku'],loc])
                          for loc in sorted(item['approved'].keys() | item['posted'].keys())}
    return dict(counts=counts, items=items)


def describe(data, exceptions):
    yield 'Return Echo | ' + ' | '.join(f'{k} {v}' for k,v in data['counts'].items())
    for item in data['items']:
        if exceptions and item['status']=='balanced':
            continue
        yield f"\n{item['return_id']} / {item['sku']}   {item['status'].upper()}"
        if item['missing']:
            yield '  Missing confirmation: ' + ', '.join(item['missing'])
            yield '  Compare only after checking the full history.'
        else:
            yield (f"  Location offsets {item['paired']} | net excess {item['over']} "
                   f"| net short {item['short']}")
        for loc, ids in item['events'].items():
            def show(side):
                return item[side].get(loc, '?' if side+'_end' in item['missing'] else 0)
            delta = '?' if item['missing'] else f"{item['difference'][loc]:+d}"
            yield (f"  {loc}   approved {show('approved')}   posted {show('posted')}   "
                   f"delta {delta}   events {', '.join(ids)}")
    yield '\nIncomplete rows show recorded amounts only. Verify events before any stock change.'


def main():
    import argparse
    import csv
    import json
    p = argparse.ArgumentParser(description='Check a prepared return credit history offline.')
    p.add_argument('file', help='UTF-8 CSV with events and completeness markers')
    fmt = p.add_mutually_exclusive_group()
    fmt.add_argument('--json', action='store_true', help='full report as JSON')
    fmt.add_argument('--exceptions', action='store_true', help='hide balanced details')
    args = p.parse_args()
    try:
        data = report(load_csv(args.file))
    except (OSError, ValueError, csv.Error) as exc:
        p.error(str(exc))
    print(json.dumps(data, sort_keys=True, indent=2) if args.json else
          '\n'.join(describe(data, args.exceptions)))


if __name__ == '__main__':
    main()
