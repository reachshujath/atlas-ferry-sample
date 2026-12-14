"""Partner Review 1.0 | Check a proposed group plan against past sessions."""
import argparse
import csv
import io
import json
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from unicodedata import normalize

DEMO = """session,group,code
W1,1,P1
W1,1,P2
W1,2,P3
W1,2,P4
W2,1,P1
W2,1,P2
W2,2,P3
W2,2,P5
PLAN,1,P1
PLAN,1,P2
PLAN,2,P3
PLAN,2,P4
"""


def pairs(groups):
    for members in groups.values():
        yield from combinations(sorted(members), 2)


def review(rows, locked=()):
    sessions = defaultdict(lambda: defaultdict(set))
    seen = set()
    spelling = {}
    attendance = defaultdict(set)
    for line, row in enumerate(rows, 2):
        if line > 5001:
            raise ValueError('maximum 5000 assignments')
        if len(row) != 3 or not all(0 < len(x) <= 40 and x.strip() == x
                                    and x.isprintable() for x in row):
            raise ValueError(f'row {line} needs three clean fields of 1 to 40 characters')
        session, group, code = row
        if session.casefold() == 'plan' and session != 'PLAN':
            raise ValueError(f'row {line} must use uppercase PLAN')
        for i, field in enumerate(row):
            key = (i, normalize('NFC', field.casefold()))
            if spelling.setdefault(key, field) != field:
                raise ValueError(f'row {line} has inconsistent case or Unicode spelling')
        if (session, code) in seen:
            raise ValueError(f'row {line} assigns a code twice in the same session')
        sessions[session][group].add(code)
        if len(sessions[session][group]) > 20:
            raise ValueError('maximum 20 people per group')
        seen.add((session, code))
        if session != 'PLAN':
            attendance[code].add(session)
    plan = sessions.pop('PLAN', None)
    if not plan or not sessions:
        raise ValueError('need PLAN and at least one earlier session')
    locations = {c: g for g, codes in plan.items() for c in codes}
    if len(locations) > 100:
        raise ValueError('maximum 100 people in PLAN')
    locked = set(locked)
    if locked - locations.keys():
        raise ValueError('each locked code must appear in PLAN')
    history = defaultdict(list)
    for session, groups in sessions.items():
        for pair in pairs(groups):
            history[pair].append(session)

    def details(items):
        return [dict(pair=p, sessions=sorted(history[p])) for p in sorted(items)]

    def unknown(items):
        return sorted((a, b) for a, b in items if attendance[a].isdisjoint(attendance[b]))

    def score(items):
        return len(items), sum(len(history[p]) for p in items)

    original = set(pairs(plan))
    initial = original.intersection(history)
    start = best = score(initial)
    suggestion = None
    for x, y in combinations(sorted(locations.keys() - locked), 2):
        a, b = locations[x], locations[y]
        if a == b:
            continue
        # Only pairs touching a moved person can change.
        left, right = plan[a] - {x}, plan[b] - {y}
        lost = {tuple(sorted((x, z))) for z in left} | {tuple(sorted((y, z))) for z in right}
        gained = {tuple(sorted((y, z))) for z in left} | {tuple(sorted((x, z))) for z in right}
        removed = initial & lost
        introduced = {p for p in gained if p in history}
        prior, extra = score(removed), score(introduced)
        candidate = tuple(start[i] - prior[i] + extra[i] for i in range(2))
        if candidate < best:
            best = candidate
            suggestion = dict(swap=[x, y], groups=[a, b], score=best,
                              removed=details(removed), introduced=details(introduced),
                              unknown_after=unknown((original - lost) | gained))
    return dict(score=start, repeated=details(initial), suggestion=suggestion,
                locked=sorted(locked), sessions=len(sessions), participants=len(locations),
                missing_history=sorted(c for c in locations if not attendance[c]),
                unknown_before=unknown(original))


def read(stream):
    rows = csv.reader(stream, strict=True)
    if next(rows, []) != ['session', 'group', 'code']:
        raise ValueError('expected header session,group,code')
    return rows


def report(data):
    def scores(s):
        return f'{s[0]} repeated pairs, {s[1]} past meetings'

    def list_pairs(label, entries):
        for entry in entries:
            x, y = entry['pair']
            print(f"  {label} {x!r} + {y!r} | " + ', '.join(map(repr, entry['sessions'])))

    def warn(entries):
        if entries:
            print('  No shared attendance recorded for these pairs. Past contact is unknown.')
            for x, y in entries:
                print(f'    {x!r} + {y!r}')

    print(f"Partner Review | {data['participants']} planned | {data['sessions']} past sessions")
    if data['locked']:
        print('Fixed group assignments |', ', '.join(map(repr, data['locked'])))
    if data['missing_history']:
        print('No history for |', ', '.join(map(repr, data['missing_history'])))
    print('Plan |', scores(data['score']))
    list_pairs('Repeated', data['repeated'])
    warn(data['unknown_before'])
    change = data['suggestion']
    if change:
        x, y = change['swap']
        a, b = change['groups']
        print(f"Consider swapping {x!r} in {a!r} with {y!r} in {b!r}")
        print('After swap |', scores(change['score']))
        list_pairs('Removed', change['removed'])
        list_pairs('Introduced', change['introduced'])
        warn(change['unknown_after'])
    else:
        print('No allowed single swap reduces the recorded score.')
    print('Only supplied history counts. Check suitability and missing records before using a swap.')


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('file', type=Path, nargs='?', help='UTF-8 assignment CSV')
    parser.add_argument('--demo', action='store_true', help='use fictional class codes')
    parser.add_argument('--lock', action='append', default=[], help='keep a code in its group, repeat as needed')
    parser.add_argument('--json', action='store_true', help='print structured results')
    args = parser.parse_args()
    if args.demo == bool(args.file):
        parser.error('choose either --demo or a CSV file')
    try:
        if args.demo:
            data = review(read(io.StringIO(DEMO)), args.lock)
        else:
            if not args.file.is_file() or args.file.stat().st_size > 2000000:
                raise ValueError('choose a regular CSV file up to 2 MB')
            with args.file.open(encoding='utf-8-sig', newline='') as stream:
                data = review(read(stream), args.lock)
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(data, indent=2))
    else:
        report(data)


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='backslashreplace')
    main()
