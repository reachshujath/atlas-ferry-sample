"""Reconstruct possible 100% coupon allocations from eligible SKU counts."""
import re


def explain(lines, limit, observed):
    if type(limit) is not int or not 1 <= limit <= 20:
        raise ValueError("Limit must be 1 to 20")
    if type(observed) is not int or not 0 <= observed <= 10**11:
        raise ValueError("Use nonnegative integer minor units")
    if not isinstance(lines,list) or not 1 <= len(lines) <= 30:
        raise ValueError("Supply 1 to 30 eligible lines")
    keys = []
    for row in lines:
        if not isinstance(row,(tuple,list)) or len(row)!=3:
            raise ValueError("Expected code, price, quantity")
        code,price,qty=row
        if not isinstance(code,str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,48}',code) or code in keys:
            raise ValueError("Use unique simple item codes")
        if type(price) is not int or not 1 <= price <= 10**9 or type(qty) is not int or not 1 <= qty <= 10000:
            raise ValueError("Expected positive integer price and quantity within limits")
        keys.append(code)
    count=min(limit,sum(q for _,_,q in lines))
    # One witness and the number of distinct line allocations, not unit permutations.
    states={(0,0):(1,())}
    steps=0
    remaining=sum(row[2] for row in lines)
    for code,price,qty in lines:
        remaining-=qty
        new={}
        for (taken,amount),(ways,example) in states.items():
            for n in range(max(0,count-taken-remaining),min(qty,count-taken)+1):
                steps+=1
                if steps>500000:
                    raise ValueError("Too many combinations for exact review")
                key=(taken+n,amount+n*price)
                if key in new:
                    w,prior=new[key]
                    new[key]=(w+ways,prior)
                else:
                    if len(new)>=50000:
                        raise ValueError("Too many totals for exact review")
                    new[key]=(ways,example+(n,))
        states=new
    totals=sorted(v for n,v in states if n==count)
    def detail(amount):
        if amount is None:
            return None
        ways,example=states[count,amount]
        return dict(discount=amount,allocations=ways,
                    example={k:v for k,v in zip(keys,example) if v})
    return dict(units=count,possible_totals=len(totals),
                cheapest=detail(totals[0]),costliest=detail(totals[-1]),
                match=detail(observed) if (count,observed) in states else None,
                below=detail(max((x for x in totals if x<observed),default=None)),
                above=detail(min((x for x in totals if x>observed),default=None)))


def money(value, digits):
    if not re.fullmatch(r'[0-9]{1,12}(?:\.[0-9]{1,3})?', value):
        raise ValueError('Use a plain nonnegative amount, e.g. 19 or 19.95')
    whole, _, fraction = value.partition('.')
    if len(fraction) > digits:
        raise ValueError('Excess precision for the chosen currency')
    return int(whole + fraction.ljust(digits, '0'))


def read_cart(path, digits):
    import csv
    import io
    with open(path, 'rb') as source:
        raw = source.read(8193)
    if len(raw) > 8192 or b'\0' in raw:
        raise ValueError('Use a CSV up to 8192 bytes without nulls')
    rows = csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    if next(rows, None) != ['code', 'unit_price', 'quantity']:
        raise ValueError('Expected code,unit_price,quantity')
    lines = []
    for row in rows:
        if len(row) != 3 or not re.fullmatch('[1-9][0-9]{0,4}', row[2]):
            raise ValueError(f'Check columns and quantity near line {rows.line_num}')
        lines.append((row[0], money(row[1], digits), int(row[2])))
        if len(lines) > 30:
            raise ValueError('Maximum 30 eligible lines')
    return lines


def review(lines, limit, observed, currency, digits):
    result = explain(lines, limit, observed)
    def display(n):
        whole, fraction = divmod(n, 10**digits)
        suffix = f'.{fraction:0{digits}d}' if digits else ''
        return f'{currency} {whole}{suffix}'
    for key in ('match', 'cheapest', 'costliest', 'below', 'above'):
        item = result[key]
        if item:
            item['amount'] = display(item['discount'])
    match = result['match']
    result.update(currency=currency, digits=digits, observed=display(observed),
                  status='unexplained' if not match else
                  'unique' if match['allocations'] == 1 else 'ambiguous',
                  cheapest_compatible=observed == result['cheapest']['discount'])
    return result


def describe(r):
    yield f"{r['units']} free unit(s) | {r['possible_totals']} distinct discount(s)"
    yield f"Observed {r['observed']} | {r['status']}"
    for key in ('match', 'cheapest', 'costliest', 'below', 'above'):
        item = r[key]
        if item:
            example = ', '.join(f'{k} x {v}' for k,v in item['example'].items())
            yield f"{key.title():10} {item['amount']} | {item['allocations']} way(s) | e.g. {example}"
    if not r['match']:
        yield 'Check eligible items, pre-tax prices, other promotions and the unit limit.'
    elif r['cheapest_compatible']:
        yield 'Consistent with cheapest first. The total alone cannot prove the rule.'
    else:
        yield 'Possible, but exceeds the cheapest allocation. Check the selection rule.'
    if r['status'] == 'ambiguous':
        yield 'Several allocations fit. Inspect line discounts before attributing the total.'


def main():
    import argparse
    import csv
    import json
    parser = argparse.ArgumentParser(description='Review one 100% item coupon offline.')
    parser.add_argument('cart', help='UTF-8 CSV with eligible lines only')
    parser.add_argument('--limit', required=True, type=int, help='free units, 1 to 20')
    parser.add_argument('--observed', required=True, help='positive discount magnitude or zero')
    parser.add_argument('--currency', default='USD', help='three uppercase letters')
    parser.add_argument('--digits', type=int, choices=range(4), default=2)
    parser.add_argument('--json', action='store_true')
    a = parser.parse_args()
    if not re.fullmatch('[A-Z]{3}', a.currency):
        parser.error('Use a three-letter uppercase currency label')
    try:
        r = review(read_cart(a.cart, a.digits), a.limit, money(a.observed, a.digits),
                   a.currency, a.digits)
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    print(json.dumps(r, indent=2) if a.json else '\n'.join(describe(r)))


if __name__ == '__main__':
    main()
