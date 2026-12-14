"""Role Draw 1.0 | Test three opening roles with and without card reuse."""
from collections import defaultdict
from math import comb
import argparse
from fractions import Fraction
import json
import re

TAGS = ('-', 'A', 'B', 'AB', 'C', 'AC', 'BC', 'ABC')


def extend(reachable, card):
    # Bit m means some assignment has filled the subset m with separate cards.
    result = reachable
    for mask in range(8):
        if reachable & (1 << mask):
            for role in (1, 2, 4):
                if card & role and not mask & role:
                    result |= 1 << (mask | role)
    return result


def odds(counts, hand, examples=None):
    if set(counts) - set(TAGS) or any(type(n) is not int or n < 0 for n in counts.values()):
        raise ValueError('use nonnegative integers with standard tags')
    total = sum(counts.values())
    if type(hand) is not int or not 1 <= hand <= min(15, total) or total > 300:
        raise ValueError('use 1 to 15 cards from a deck of at most 300')
    states = {(0, 0, 1): 1}
    samples = {(0, 0, 1): ()}
    for card, tag in enumerate(TAGS):
        size = counts.get(tag, 0)
        if not size:
            continue
        next_states = defaultdict(int)
        next_samples = {}
        for (used, union, reachable), weight in states.items():
            reach = reachable
            for k in range(min(size, hand - used) + 1):
                if k:
                    reach = extend(reach, card)
                key = used + k, union | (card if k else 0), reach
                if key not in next_samples:
                    next_samples[key] = samples[used, union, reachable] + (tag,) * k
                next_states[key] += weight * comb(size, k)
        states, samples = next_states, next_samples
    outcomes = {'distinct': 0, 'reuse_only': 0, 'missing_role': 0}
    for (used, union, reach), weight in states.items():
        if used == hand:
            kind = 'distinct' if reach & 128 else 'reuse_only' if union == 7 else 'missing_role'
            outcomes[kind] += weight
            if examples is not None:
                examples.setdefault(kind, list(samples[used, union, reach]))
    assert sum(outcomes.values()) == comb(total, hand)
    return dict(hands=comb(total, hand), **outcomes)


def parse_deck(spec):
    counts = {}
    for token in spec.split(','):
        name, sep, number = token.strip().partition('=')
        if name not in TAGS or not sep or not re.fullmatch('[0-9]{1,3}', number):
            raise ValueError('expected TAG=count pairs such as A=4,AB=2,C=6,-=28')
        if name in counts:
            raise ValueError('merge duplicate entries for ' + name)
        counts[name] = int(number)
    return counts


def summarize(deck, hand):
    examples = {}
    result = odds(deck, hand, examples)
    result['reuse_allowed'] = result['distinct'] + result['reuse_only']
    return dict(deck=deck, size=sum(deck.values()), hand=hand, counts=result, examples=examples)


def rate(report, name):
    return Fraction(report['counts'][name], report['counts']['hands'])


def percent(r):
    if 0 < abs(r) < Fraction(1, 1000000):
        return f'{float(100*r):.4g}'
    if 1 > r > Fraction(999999, 1000000):
        return '>99.9999'
    return f'{float(100*r):.4f}'


def show(title, report):
    print(f"{title} | Draw {report['hand']} from {report['size']} | {report['counts']['hands']:,} hands")
    print('  ' + ', '.join(f'{t}={report["deck"][t]}' for t in TAGS if report['deck'].get(t)))
    for tag, label in [('distinct', 'Separate cards'), ('reuse_allowed', 'Reuse allowed'),
                       ('reuse_only', 'Only with reuse'), ('missing_role', 'Missing a role')]:
        r = rate(report, tag)
        print(f'  {label:18} {percent(r):>11}%   ({r})')
    print('  Reuse allowed includes separate-card successes.')
    for key, label in [('distinct', 'Separate cards work'), ('reuse_only', 'Must reuse a card')]:
        if key in report['examples']:
            print(f'  {label} | ' + ' '.join(report['examples'][key]))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--demo', action='store_true', help='use a four-card example')
    source.add_argument('--deck', help='counts such as A=4,B=4,C=4,AB=2,-=26 (use --deck=-=4,A=1 for a leading dash)')
    parser.add_argument('--hand', type=int, help='number to draw, 1 to 15')
    parser.add_argument('--swap', metavar='FROM:TO', help='replace one card, e.g. --swap=-:B')
    parser.add_argument('--json', action='store_true', help='return counts and examples as JSON')
    args = parser.parse_args()
    if args.demo and args.hand is not None:
        parser.error('demo uses a fixed three-card hand')
    if not args.demo and args.hand is None:
        parser.error('supply --hand with --deck')
    try:
        deck = parse_deck('AB=1,A=1,C=1,-=1' if args.demo else args.deck)
        hand = 3 if args.demo else args.hand
        data = {'original': summarize(deck, hand)}
        if args.swap is not None:
            old, sep, new = args.swap.partition(':')
            if not sep or not deck.get(old) or new not in TAGS or old == new:
                raise ValueError('swap needs one available tag and a different destination tag')
            revised = deck.copy()
            revised[old] -= 1
            revised[new] = revised.get(new, 0) + 1
            data['revised'] = summarize(revised, hand)
            diff = rate(data['revised'], 'distinct') - rate(data['original'], 'distinct')
            data['change_in_distinct_probability'] = str(diff)
    except ValueError as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(data, indent=2))
        return
    show('Original', data['original'])
    if 'revised' in data:
        show('Revised', data['revised'])
        print('Separate-card change | ' + ('+' if diff > 0 else '') +
              percent(diff) + f' percentage points (probability change {diff})')


if __name__ == '__main__':
    main()
