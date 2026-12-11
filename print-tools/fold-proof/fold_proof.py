"""Build a named sheet checklist for one left-bound, saddle-stitched zine."""
import argparse
import csv
from pathlib import Path
from html import escape


def plan(titles):
    if len(titles) < 2 or any(not label.strip() for label in titles):
        raise ValueError("Give each page a title, including the front and back covers.")
    # Insert padding before the back cover so the back remains on the outside.
    pages = list(titles[:-1]) + ["[padding]"] * (-len(titles) % 4) + [titles[-1]]
    count = len(pages)
    for i in range(count // 4):
        low = 2 * i + 1
        high = count - 2 * i
        for side, left, right in (("Outside", high, low), ("Reverse", low + 1, high - 1)):
            yield [i + 1, side, left, pages[left - 1], right, pages[right - 1], ""]


HEADERS = ["Sheet", "Side", "Left folio", "Left title", "Right folio", "Right title", "Checked"]


def write_html(out, rows):
    out.write('<!doctype html><html lang="en"><meta charset="utf-8"><title>Fold Proof</title>'
              '<style>body{font:16px system-ui;margin:4%}table{border-collapse:collapse;width:100%}'
              'td,th{border:1px solid #777;padding:.6em;text-align:left;overflow-wrap:anywhere}'
              'tr{break-inside:avoid}</style><h1>Fold Proof</h1>'
              '<p>Start with sheet 1 on the outside. Compare both sides with the upright proof. '
              'Mark each row after checking the titles and orientation.</p><table><thead><tr>')
    for title in HEADERS:
        out.write('<th>' + title + '</th>')
    out.write('</tr></thead><tbody>')
    for row in rows:
        out.write('<tr>' + ''.join('<td>' + escape(str(cell)) + '</td>' for cell in row) + '</tr>')
    out.write('</tbody></table></html>')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("titles", type=Path, help="UTF-8 file with one title per page in reading order")
    cli.add_argument("sheet", type=Path, help="new .csv or printable .html file")
    args = cli.parse_args()
    suffix = args.sheet.suffix.lower()
    if suffix not in (".html", ".csv"):
        cli.error("choose a new .csv or .html output file")
    try:
        labels = args.titles.read_text(encoding="utf-8-sig").splitlines()
        rows = list(plan(labels))
        with args.sheet.open("x", encoding="utf-8-sig", newline="") as out:
            if suffix == ".html":
                write_html(out, rows)
                return
            writer = csv.writer(out)
            writer.writerow(HEADERS)
            for row in rows:
                for index in (3, 5):
                    if row[index].lstrip().startswith(("=", "@", "+", "-")):
                        row[index] = "'" + row[index]
                writer.writerow(row)
    except (ValueError, OSError) as exc:
        cli.exit(2, f"Could not make sheet: {exc}\n")


if __name__ == "__main__":
    main()
