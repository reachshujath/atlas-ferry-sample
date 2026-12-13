"""Room Relay 1.0 | Check one day of room bookings and speaker transfers offline."""
# Free for personal and commercial use. AI-assisted development.
import argparse
import csv
from datetime import datetime
import io
import json
from pathlib import Path
import sys
from unicodedata import normalize

AGENDA = """session,start,end,room,speakers
Opening,09:00,09:30,Hall,Host|Guest
Panel,09:34,10:00,Studio,Guest|Chair
QandA,09:55,10:10,Studio,Chair
Closing,10:10,10:25,Hall,Guest
"""
ROUTES = """from,to,minutes
Hall,Studio,7
"""


def table(path, columns, demo):
    name = path.name if path else "demo"
    source = path.open(encoding="utf-8-sig", newline="") if path else io.StringIO(demo)
    with source as f:
        reader = csv.reader(f, strict=True)
        header = columns.split()
        if next(reader, None) != header:
            raise ValueError(f"{name}: expected {','.join(header)}")
        for row in reader:
            if not row:
                continue
            if len(row) != len(header) or any(not x or x != x.strip() or not x.isprintable() for x in row):
                raise ValueError(f"{name}: invalid fields at line {reader.line_num}")
            yield [normalize("NFC", x) for x in row]


def minutes(t):
    try:
        dt = datetime.strptime(t, "%H:%M")
        if dt.strftime("%H:%M") == t:
            return 60 * dt.hour + dt.minute
    except ValueError:
        pass
    raise ValueError(f"expected HH:MM, got {t!r}")


def check(agenda, routes):
    travel = {}
    for origin, dest, time in table(routes, "from to minutes", ROUTES):
        if (origin, dest) in travel or not time.isdecimal() or origin == dest or int(time) > 1440:
            raise ValueError(f"invalid or duplicate route {origin} to {dest}")
        travel[origin, dest] = int(time)
    groups = {}
    ids = set()
    for key, start, end, room, people in table(agenda, "session start end room speakers", AGENDA):
        a, b = minutes(start), minutes(end)
        speakers = [x.strip() for x in people.split("|")]
        if key in ids or b <= a or "" in speakers or len(set(speakers)) != len(speakers):
            raise ValueError(f"check session ID, duration or speaker list: {key}")
        ids.add(key)
        for resource in [("room", room)] + [("speaker", x) for x in speakers]:
            groups.setdefault(resource, []).append((a, b, key, room))
    if not ids:
        raise ValueError("empty agenda")
    for (kind, name), events in sorted(groups.items()):
        events.sort()
        for i, (a, b, key, room) in enumerate(events):
            for j in range(i + 1, len(events)):
                start, end, other, dest = events[j]
                if start >= b:
                    break
                yield dict(resource=kind, name=name, first=key, second=other,
                           issue="overlap", minutes=min(end, b) - start)
        if kind == "room":
            continue
        # Keep the last-finishing session of each overlapping group.
        last = events[0]
        for current in events[1:]:
            a, b, key, room = last
            start, end, other, dest = current
            gap = start - b
            if gap >= 0 and room != dest:
                required = travel.get((room, dest))
                item = dict(resource=kind, name=name, first=key, second=other,
                            origin=room, destination=dest, available=gap)
                if required is None:
                    yield dict(**item, issue="route unknown")
                elif gap < required:
                    yield dict(**item, issue="short transfer", required=required, short_by=required-gap)
            if end > b:
                last = current


def describe(r):
    title = "{resource} {name} | {first} -> {second}".format(**r)
    if r["issue"] == "overlap":
        return title + " | overlap: {minutes} min".format(**r)
    title += " | {origin} to {destination}: {available} min available".format(**r)
    if r["issue"] == "route unknown":
        return title + ", route unknown"
    return title + ", need {required} min ({short_by} min short)".format(**r)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("files", nargs="*", type=Path, help="agenda.csv routes.csv")
    cli.add_argument("--demo", action="store_true", help="try the built-in example")
    cli.add_argument("--json", action="store_true", help="print structured output")
    args = cli.parse_args()
    if len(args.files) != (0 if args.demo else 2):
        cli.error("provide agenda.csv routes.csv or --demo")
    try:
        findings = []
        for row in check(*(args.files or [None, None])):
            if len(findings) >= 10000:
                raise ValueError("over 10,000 findings: check the input or split by day")
            findings.append(row)
    except (ValueError, OSError, csv.Error) as err:
        cli.exit(2, f"{ascii(str(err))}\n")
    caution = "Resolve overlaps and rerun before relying on transfer checks." if any(
        r["issue"] == "overlap" for r in findings) else ""
    if args.json:
        print(json.dumps(dict(findings=findings, caution=caution), indent=2))
    else:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(errors="backslashreplace")
        print(f"Room Relay | {len(findings)} findings")
        for r in findings:
            print("-", describe(r))
        if caution:
            print(caution)
    return int(bool(findings))


if __name__ == "__main__":
    sys.exit(main())
