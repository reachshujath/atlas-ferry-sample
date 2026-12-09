"""Compare two independent shelf counts. Python 3.8+, standard library only."""
import argparse
import csv
import json
from html import escape
from pathlib import Path


def counts(path):
    result = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.DictReader(source, strict=True)
        if rows.fieldnames != ["bin", "sku", "count"]:
            raise ValueError(f"{path.name}: expected bin,sku,count")
        for row in rows:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{path.name} line {rows.line_num}: wrong number of columns")
            key = (row["bin"].strip(), row["sku"].strip())
            value = row["count"].strip()
            if not all(key) or key in result:
                raise ValueError(f"{path.name} line {rows.line_num}: blank or repeated bin/SKU")
            if not (value.isascii() and value.isdecimal() and len(value)<=12):
                raise ValueError(f"{path.name} line {rows.line_num}: enter a whole count, including an explicit 0")
            result[key] = int(value)
    return result


def reconcile(first, second):
    checks = []
    agreed = 0
    for location, sku in sorted(first.keys() | second.keys()):
        key = location, sku
        a, b = first.get(key), second.get(key)
        if a == b:
            agreed += 1
        else:
            checks.append(dict(bin=location, sku=sku, first=a, second=b,
                               reason="missing count" if None in (a,b) else "different counts"))
    return dict(agreed=agreed, recount=checks)


def reader_report(result):
    rows = []
    for item in result["recount"]:
        fields = [item["bin"], item["sku"], item["first"], item["second"]]
        cells = "".join("<td>" + escape(str(value) if value is not None else "Missing") + "</td>"
                        for value in fields)
        rows.append("<tr>" + cells + "<td></td></tr>")
    return ("<!doctype html><html lang=en><meta charset=utf-8><title>Second Count</title>"
            "<style>body{font:16px system-ui;margin:2rem}table{border-collapse:collapse}"
            "td,th{padding:.5em;border:1px solid #555;text-align:left}tr{break-inside:avoid}"
            "thead{display:table-header-group}</style><h1>Shelf recount</h1>"
            f"<p>{result['agreed']} agreed entries. {len(rows)} to check on the shelf.</p>"
            "<table><thead><tr><th>Bin</th><th>SKU</th><th>First count</th>"
            "<th>Second count</th><th>Verified count</th></tr></thead><tbody>"
            + "".join(rows) + "</tbody></table></html>")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("files", type=Path, nargs="*", help="two UTF-8 CSVs with header bin,sku,count")
    cli.add_argument("--demo", action="store_true", help="run the built-in two-counter example")
    cli.add_argument("--html", type=Path, help="create a new printable recount sheet")
    args = cli.parse_args()
    try:
        if args.demo and not args.files:
            first = {("A1", "0014"): 0, ("B3", "Blue-M"): 8, ("B3", "Red-L"): 2}
            second = {("A1", "0014"): 0, ("B3", "Blue-M"): 7, ("B4", "New-S"): 0}
        elif len(args.files) == 2 and not args.demo:
            left, right = args.files
            if left.samefile(right):
                raise ValueError("Select two separate count files")
            first, second = counts(left), counts(right)
        else:
            cli.error("Choose two CSV files or --demo")
        result = reconcile(first, second)
        if args.html:
            report = reader_report(result)
            with args.html.open("x", encoding="utf-8") as output:
                output.write(report)
        else:
            print(json.dumps(result, indent=2, ensure_ascii=False))
    except (OSError, ValueError, csv.Error) as exc:
        cli.exit(2, f"Count comparison failed: {exc}\n")
