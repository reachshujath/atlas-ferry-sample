"""Line Twins 1.0 | Check existing classroom bingo cards offline. AI-assisted."""
import argparse
import csv
import io
import json
import re
import sys
from html import escape
from pathlib import Path
from collections import defaultdict
from itertools import combinations
from math import isqrt
from unicodedata import normalize


def paths(n, diagonal):
    result = {}
    for i in range(n):
        result[f"R{i+1}"] = tuple(range(i*n, i*n+n))
        result[f"C{i+1}"] = tuple(range(i, n*n, n))
    if diagonal:
        result["D1"] = tuple(i*n+i for i in range(n))
        result["D2"] = tuple(i*n+n-1-i for i in range(n))
    return result


def check(cards, diagonal=True, free=False):
    """Rows in reading order. '*' marks a free centre. Exact best single swap."""
    if type(diagonal) is not bool or type(free) is not bool:
        raise ValueError("Expected boolean options")
    if not isinstance(cards, (list,tuple)) or not 2 <= len(cards) <= 200:
        raise ValueError("Supply 2 to 200 cards")
    if not isinstance(cards[0], (list,tuple)) or len(cards[0]) not in (9,16,25):
        raise ValueError("Use 3, 4 or 5 cells per side")
    n = isqrt(len(cards[0]))
    if free and n == 4:
        raise ValueError("No single centre on even cards")
    centre = n*n//2 if free else None
    lines = paths(n, diagonal)
    owners = defaultdict(list)
    boards = []
    for number, row in enumerate(cards, 1):
        if not isinstance(row, (list,tuple)) or len(row) != n*n:
            raise ValueError(f"Card {number} has the wrong length")
        if any(not isinstance(s,str) or not s.strip() or len(s)>100 for s in row):
            raise ValueError(f"Card {number} needs short nonblank text")
        cells = [normalize("NFC", s.strip().casefold()) for s in row]
        if len(set(cells)) != len(cells) or any((s == "*") != (i == centre) for i,s in enumerate(cells)):
            raise ValueError(f"Check repeated words or free centre on card {number}")
        boards.append(cells)
        for label,indices in lines.items():
            key = frozenset(cells[i] for i in indices if i != centre)
            owners[key].append((number,label))
    groups = [dict(words=sorted(k), lines=v) for k,v in owners.items() if len(v)>1]
    score = sum(len(v)*(len(v)-1)//2 for v in owners.values())
    best = score
    swap = None
    # Count changes relative to all other cards. Distinct cells guarantee that
    # two lines on this card cannot have the same required words.
    for number,cells in enumerate(boards,1):
        original = {name:frozenset(cells[i] for i in ix if i != centre)
                    for name,ix in lines.items()}
        own = set(original.values())
        crowded = [k for k in original if len(owners[original[k]])>1]
        if not crowded:
            continue
        for i,j in combinations(range(n*n),2):
            if centre in (i,j):
                continue
            changed = [k for k,ix in lines.items() if (i in ix) != (j in ix)]
            if not any(k in crowded for k in changed):
                continue
            new_score = score
            for name in changed:
                old = original[name]
                new = old ^ {cells[i],cells[j]}
                new_score += len(owners.get(new,())) - int(new in own) - (len(owners[old])-1)
            if new_score < best:
                best = new_score
                swap = dict(card=number, positions=[i+1,j+1])
                if best == 0:
                    break
        if best == 0:
            break
    return dict(groups=groups, line_pairs=score, suggestion=swap, pairs_after=best)


DEMO = """card,1,2,3,4,5,6,7,8,9
Oak,rain,wind,sun,hill,sea,tree,lake,river,cloud
Elm,sun,snow,sky,rain,star,ice,wind,moon,fog
"""


def read_cards(path):
    if path is None:
        text = DEMO
    else:
        if not path.is_file():
            raise ValueError("Choose a local CSV file")
        with path.open("rb") as stream:
            raw = stream.read(3000001)
        if len(raw) > 3000000:
            raise ValueError("File exceeds 3 MB")
        text = raw.decode("utf-8-sig")
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    head = next(reader, [])
    if len(head) not in (10, 17, 26) or head != ["card", *map(str, range(1,len(head)))]:
        raise ValueError("Start with card,1,2,... through 9, 16 or 25")
    ids, cards = [], []
    for row in reader:
        if not row:
            continue
        if len(cards) == 200:
            raise ValueError("At most 200 cards")
        if len(row) != len(head) or any(not s.isprintable() for s in row):
            raise ValueError(f"Check cell count and nonprinting characters at line {reader.line_num}")
        if not re.fullmatch("[A-Za-z0-9_-]{1,32}", row[0]) or row[0].lower() in {s.lower() for s in ids}:
            raise ValueError(f"Use a unique short ID at line {reader.line_num}")
        ids.append(row[0])
        cards.append(row[1:])
    return ids, cards


def review(ids, cards, diagonal, free):
    result = check(cards, diagonal, free)
    n = isqrt(len(cards[0]))
    result.update(size=n, cards=len(cards), diagonals=diagonal, free_centre=free)
    for group in result["groups"]:
        group["lines"] = [(ids[i-1], label) for i,label in group["lines"]]
    move = result["suggestion"]
    if move:
        k = move["card"] - 1
        i,j = (v-1 for v in move["positions"])
        before = cards[k]
        after = before.copy()
        after[i],after[j] = before[j],before[i]
        move.update(card=ids[k], before=before, after=after,
                    coordinates=[f"R{x//n+1}C{x%n+1}" for x in (i,j)])
    return result


def display(r, html):
    n = r["size"]
    out = []
    if html:
        out.append("""<!DOCTYPE html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Line Twins | Class set</title>
<style>
body{max-width:52rem;margin:auto;padding:4%;font:1rem/1.5 system-ui;color:#143438}
h1{border-top:6px solid #00796d;padding-top:1rem;margin:0}h2{font-size:1.25rem}
h1,h2,h3{break-after:avoid}p{overflow-wrap:anywhere;break-inside:avoid}
table{width:100%;border-collapse:collapse;table-layout:fixed;break-inside:avoid}
th,td{border:1px solid #8babab;padding:.45em;text-align:center;overflow-wrap:anywhere}
td{white-space:pre-wrap}th{background:#eef5f4}th:first-child{width:2em}
.pick{background:#fff2cd;border:3px solid #915400;font-weight:bold}
</style><body>""")
    def say(value, tag="p"):
        out.append(f"<{tag}>{escape(value)}</{tag}>" if html else value)
    say("Line Twins", "h1")
    rule = "Rows, columns" + (" and diagonals" if r["diagonals"] else " only")
    say(f"{r['cards']} cards | {n} x {n} | {rule}" + (" | Free centre" if r["free_centre"] else ""))
    say(f"Shared line pairs: {r['line_pairs']} before, {r['pairs_after']} after", "h2")
    say("Different lines can still finish on the same call.")
    move = r["suggestion"]
    if move:
        a,b = move["coordinates"]
        say(f"Card {move['card']} | Swap {a} with {b}", "h2")
        say("Change only the two marked cells. Check your edited deck again.")
        for key in ("before", "after"):
            say(key.title(), "h3")
            cols = [f"C{i+1}" for i in range(n)]
            if html:
                out.append("<table><tr><th></th>" + "".join(f"<th>{x}</th>" for x in cols) + "</tr>")
            for y in range(n):
                row = []
                for x in range(n):
                    index = y*n+x
                    val = move[key][index]
                    mark = index+1 in move["positions"]
                    if html:
                        style = ' class="pick"' if mark else ""
                        row.append(f"<td{style}><bdi>{escape(val)}</bdi></td>")
                    else:
                        row.append(cols[x]+"="+("["+val+"]" if mark else val))
                out.append(f"<tr><th>R{y+1}</th>{''.join(row)}</tr>" if html
                           else f"R{y+1}  "+" | ".join(row))
            if html:
                out.append("</table>")
    elif r["line_pairs"]:
        say("No single swap reduces this total. Try revising more than one card.")
    else:
        say("No shared winning lines found.")
    if r["groups"]:
        say("Shared lines in the original set", "h2")
        say("R = row, C = column, D1 starts at top left, D2 at top right.")
        for group in r["groups"]:
            say(" / ".join(f"{card} {line}" for card,line in group["lines"])
                + " — " + json.dumps(group["words"], ensure_ascii=False))
    if html:
        out.append("</body></html>")
    return "\n".join(out)


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("file", nargs="?", type=Path)
    cli.add_argument("--demo", action="store_true", help="try two vocabulary cards")
    cli.add_argument("--free", action="store_true", help="require * at the centre of every odd grid")
    cli.add_argument("--straight", action="store_true", help="ignore both diagonals")
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--json", action="store_true")
    group.add_argument("--html", action="store_true", help="write printable HTML to standard output")
    args = cli.parse_args()
    if args.demo == bool(args.file) or (args.demo and args.free):
        cli.error("Choose one CSV file or --demo. Demo has no free centre.")
    try:
        ids, cards = read_cards(args.file)
        result = review(ids, cards, not args.straight, args.free)
    except (ValueError, OSError, csv.Error) as error:
        cli.error(str(error))
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, indent=2) if args.json else display(result, args.html))


if __name__ == "__main__":
    main()
