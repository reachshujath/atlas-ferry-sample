"""Redirect Receipt | Compare a baseline export, imported rows and a fresh export locally."""
# Version 1.0. Free for personal and commercial use. AI-assisted development.
from html import escape
import sys
import argparse
import csv
import json
from pathlib import Path


def read(path):
    data = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        if sorted(header) != ["Redirect from", "Redirect to"]:
            raise ValueError(f"{path}: use exactly Redirect from and Redirect to columns")
        i = header.index("Redirect from")
        for row in reader:
            if not row:
                continue
            where = f"{path} line {reader.line_num}"
            if len(row) != 2 or any(not s or s != s.strip() or not s.isprintable() for s in row):
                raise ValueError(f"{where}: expected two nonempty clean fields")
            source, target = row[i], row[1-i]
            if source in data:
                raise ValueError(f"{where}: duplicate source {source!r}")
            data[source] = target
    return data


def audit(before, batch, after):
    if not batch:
        raise ValueError("Import list is empty")
    for path in sorted(before.keys() | batch.keys() | after.keys()):
        old, new = before.get(path), after.get(path)
        wanted = batch.get(path, old)
        if path in batch:
            if new == wanted:
                status = "already matched" if old == wanted else "matches plan"
            elif new is None:
                status = "missing planned path"
            elif old == new:
                status = "still old target"
            else:
                status = "different target"
        elif old == new:
            continue
        elif new is None:
            status = "outside batch: missing"
        elif old is None:
            status = "outside batch: added"
        else:
            status = "outside batch: changed"
        yield dict(path=path, before=old, expected=wanted, observed=new, status=status,
                   review=new != wanted)


SCOPE = ("Compare full exports from the same store. Missing means absent from the supplied file. "
         "Filtered exports and concurrent edits can produce differences. No live URLs were checked.")


def report(result):
    def cell(value):
        return '<i>absent</i>' if value is None else escape(value)
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Redirect Receipt | Import review</title>
<style>
body{max-width:1100px;margin:4% auto;padding:0 4%;color:#173342;font:16px/1.5 system-ui,sans-serif}
header{border-top:6px solid #14796d;padding-top:16px} h1{margin:0;font-size:2em}
p{max-width:85ch}strong{color:#09675d}i{color:#586674}
table{border-collapse:collapse;table-layout:fixed;width:100%;font-size:.92em}
th,td{text-align:left;vertical-align:top;overflow-wrap:anywhere;padding:10px;border-bottom:1px solid #acbec5}
th{background:#e6f3ef}td:first-child{font-weight:600}tr{break-inside:avoid}
.warn td:last-child{color:#953400;font-weight:bold}small{letter-spacing:2px}
@media print{@page{size:landscape;margin:14mm}body{margin:0;padding:0;font-size:11pt}}
</style><body><header><small>STORE MIGRATION / REDIRECT RECEIPT</small>""",
             '<h1>' + ('Example · ' if result['demo'] else '') + str(result['review']) + ' to review</h1>',
             '<strong>Before {before} &nbsp; / &nbsp; Batch {planned} &nbsp; / &nbsp; After {after}</strong></header>'.format(**result),
             '<p>' + escape(result['scope']) + '</p>',
             '<p>Check the export scope first. Compare each flagged source with the store admin before making changes. '
             'Outside the batch, the expected target is the previous one. Unchanged outside rows are omitted.</p>',
             '<table><thead><tr><th>Source</th><th>Before</th><th>Expected</th><th>After</th><th>Result</th></tr></thead><tbody>']
    for row in sorted(result['rows'], key=lambda r: not r['review']):
        parts.append('<tr class="warn">' if row['review'] else '<tr>')
        for key in ('path', 'before', 'expected', 'observed', 'status'):
            parts.append('<td>' + cell(row[key]) + '</td>')
        parts.append('</tr>')
    return ''.join(parts) + '</tbody></table></body></html>'


def main():
    cli = argparse.ArgumentParser(description=__doc__, epilog=SCOPE)
    cli.add_argument("files", type=Path, nargs="*", help="before.csv batch.csv after.csv, in that order")
    cli.add_argument("--demo", action="store_true", help="try a built-in example without CSVs")
    cli.add_argument("--html", type=Path, help="create a new printable HTML report")
    cli.add_argument("--empty-before", action="store_true", help="confirm a header-only baseline is intentional")
    args = cli.parse_args()
    try:
        if args.demo:
            if args.files or args.empty_before:
                cli.error("demo cannot be mixed with export inputs")
            tables = [{"/blue":"/old-blue", "/red":"/old-red", "/spare":"/stock", "/campaign":"/summer"},
                      {"/blue":"/new-blue", "/red":"/new-red", "/green":"/new-green"},
                      {"/blue":"/new-blue", "/red":"/old-red", "/campaign":"/winter"}]
        else:
            if len(args.files) != 3 or len({p.resolve() for p in args.files}) != 3:
                cli.error("choose three distinct files: before.csv batch.csv after.csv")
            tables = [read(p) for p in args.files]
            if not tables[0] and not args.empty_before:
                cli.error("empty baseline: check export scope or confirm with --empty-before")
            if not tables[2]:
                cli.error("empty final export: check export scope and import completion")
        rows = list(audit(*tables))
        count = sum(row["review"] for row in rows)
        result = dict(demo=args.demo, scope=SCOPE, before=len(tables[0]), planned=len(tables[1]),
                      after=len(tables[2]), review=count, rows=rows)
        if args.html:
            if args.html.suffix.lower() != '.html':
                cli.error("choose a new .html filename")
            page = report(result)
            with args.html.open("x", encoding="utf-8") as out:
                out.write(page)
            print(f"Report created. {count} to review. {SCOPE}", file=sys.stderr)
        else:
            print(json.dumps(result, indent=2))
        return int(bool(count))
    except (ValueError, OSError, RuntimeError, csv.Error) as exc:
        cli.exit(2, f"{exc}\n")


if __name__ == "__main__":
    sys.exit(main())
