"""Chapter Drift 1.0 | Compare Audacity standard labels with chapter notes offline.
Free for personal and commercial use. AI-assisted development.
"""
import argparse
from decimal import Decimal, ROUND_HALF_UP, ROUND_DOWN
from pathlib import Path
import re
import sys
import unicodedata


def read_track(path, notes=False):
    entries = {}
    seen = {}
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        where = f"{path}:{number}"
        if notes:
            match = re.fullmatch(r"([0-9]{2,6}):([0-5][0-9]):([0-5][0-9])[ \t]+(.*)", line.lstrip(" \t"))
            if not match:
                raise ValueError(f"{where}: expected HH:MM:SS and a title")
            hours, minutes, secs, title = match.groups()
            start = Decimal(int(hours) * 3600 + int(minutes) * 60 + int(secs))
        else:
            fields = line.split("\t")
            if len(fields) != 3 or not all(re.fullmatch(r"[0-9]{1,10}(?:\.[0-9]{1,12})?", t) for t in fields[:2]):
                raise ValueError(f"{where}: expected start, end and title separated by tabs")
            start, end = map(Decimal, fields[:2])
            title = fields[2]
            if end < start:
                raise ValueError(f"{where}: end precedes start")
        title = unicodedata.normalize("NFC", " ".join(title.split()))
        if not title or not title.isprintable():
            raise ValueError(f"{where}: missing or non-printable title")
        key = title.casefold()
        if key in seen:
            raise ValueError(f"{where}: ambiguous title {title!r}, also on line {seen[key]}")
        seen[key] = number
        entries[key] = (title, start)
    if not entries:
        raise ValueError(f"{path}: empty chapter list")
    return entries


def clock(seconds):
    hours, rem = divmod(int(seconds), 3600)
    return f"{hours:02}:{rem // 60:02}:{rem % 60:02}"


def review(markers, notes, rounding):
    findings = []
    for name, track in (("markers", markers), ("notes", notes)):
        previous = None
        for title, time in track.values():
            if previous is not None and time <= previous:
                findings.append(f"Check {name} order: {title} does not start after the previous entry")
            previous = time
    common = markers.keys() & notes.keys()
    positions = {key: i for i, key in enumerate((k for k in notes if k in common), 1)}
    rank = 0
    used = {}
    for key, (title, time) in markers.items():
        target = int(time.to_integral_value(rounding=rounding))
        if target in used:
            findings.append(f"Same whole second {clock(target)}: {used[target]} / {title}")
        used[target] = title
        if key not in notes:
            findings.append(f"Only in markers: {clock(target)} {title}")
            continue
        rank += 1
        label, when = notes[key]
        if positions[key] != rank:
            findings.append(f"Reordered: {title} | shared position {rank} in markers, {positions[key]} in notes")
        if label != title:
            findings.append(f"Check spelling: {title!r} in markers vs {label!r} in notes")
        delta = int(when) - target
        if delta:
            findings.append(f"Timing: {title} | label {time}s -> {clock(target)} | notes {clock(when)} ({delta:+d}s)")
    for key, (title, time) in notes.items():
        if key not in markers:
            findings.append(f"Only in notes: {clock(time)} {title}")
    return findings


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("markers", type=Path, help="UTF-8 Audacity standard labels")
    cli.add_argument("notes", type=Path, help="UTF-8 text, one HH:MM:SS Title per line")
    cli.add_argument("--nearest", action="store_true", help="round label starts to nearest second, halves up (default: floor)")
    args = cli.parse_args()
    try:
        markers = read_track(args.markers)
        notes = read_track(args.notes, notes=True)
        results = review(markers, notes, ROUND_HALF_UP if args.nearest else ROUND_DOWN)
    except (OSError, ValueError) as err:
        cli.exit(2, f"{err}\n")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    mode = "nearest, halves up" if args.nearest else "floor"
    print(f"Chapter Drift | {len(markers)} markers | {len(notes)} notes | {mode}")
    for result in results:
        print("-", result)
    print(f"{len(results)} finding(s) to review.")
    return int(bool(results))


if __name__ == "__main__":
    sys.exit(main())
