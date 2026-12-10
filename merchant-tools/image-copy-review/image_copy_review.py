"""Make an editorial worksheet from images in saved UTF-8 HTML pages."""
import argparse
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import sys


class ImageList(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []

    def handle_starttag(self, tag, attributes):
        if tag != "img":
            return
        attrs = {}
        for key, value in attributes:
            attrs.setdefault(key, value or "")
        alt = attrs.get("alt", "")
        if "alt" not in attrs:
            review = "Missing attribute"
        elif not alt:
            review = "Empty — confirm decorative intent"
        elif not alt.strip():
            review = "Whitespace only — review intent"
        else:
            review = "Text present — review in context"
        source = ""
        source_field = ""
        for key in ("data-src", "data-lazy-src", "data-srcset", "data-lazy-srcset", "src", "srcset"):
            value = attrs.get(key, "").strip()
            if value:
                source_field = key
                source = "(embedded image)" if value.lower().startswith("data:") else value
                break
        self.images.append(dict(line=self.getpos()[0], field=source_field,
                                image=source, alt=alt, review=review))


def inventory(name, markup):
    parser = ImageList()
    parser.feed(markup)
    parser.close()
    return dict(page=name, images=parser.images)


def worksheet(pages):
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8">',
             '<title>Image Copy Review</title><style>body{font:1em system-ui;margin:3%}'
             'table{width:100%;border-collapse:collapse}td,th{border:1px solid #999;'
             'padding:.5em;text-align:left;overflow-wrap:anywhere}tr{break-inside:avoid}'
             'td:last-child{min-width:8em}h2{break-after:avoid}</style>',
             '<h1>Image Copy Review</h1><p>Review each image on its original page. '
             'Record the intended purpose and any revised wording in the last column.</p>']
    for page in pages:
        parts.append('<h2>' + escape(page['page']) + '</h2>')
        if not page['images']:
            parts.append('<p>No img elements found in the saved markup.</p>')
            continue
        parts.append('<table><thead><tr><th>Line</th><th>Image reference</th>'
                     '<th>Current alt</th><th>Review</th><th>Decision or new copy</th>'
                     '</tr></thead><tbody>')
        for row in page['images']:
            reference = f"{row['field']} = {row['image']}" if row['field'] else '(unspecified)'
            cells = (str(row['line']), reference, row['alt'], row['review'], '')
            parts.append('<tr>' + ''.join('<td>' + escape(cell) + '</td>' for cell in cells) + '</tr>')
        parts.append('</tbody></table>')
    return '\n'.join(parts) + '</html>'


DEMO = """<h1>Red ceramic mug</h1>
<img data-src="mug-front.png" alt="Red mug with a square handle">
<img src="mug-base.png">
<img src="divider.png" alt="">"""


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('pages', nargs='*', type=Path, help='saved HTML file(s)')
    cli.add_argument('--demo', action='store_true', help='review a built-in example')
    cli.add_argument('--html', action='store_true', help='produce a printable UTF-8 worksheet')
    cli.add_argument('-o', '--output', type=Path, help='write to a new file (default: stdout)')
    args = cli.parse_args()
    if args.demo == bool(args.pages):
        cli.error('provide saved pages or use --demo')
    try:
        pages = ([inventory('Sample mug page', DEMO)] if args.demo else
                 [inventory(str(p), p.read_text(encoding='utf-8-sig')) for p in args.pages])
        result = worksheet(pages) if args.html else json.dumps(pages, ensure_ascii=False, indent=2)
        if args.output:
            with args.output.open('x', encoding='utf-8') as out:
                out.write(result + '\n')
        else:
            sys.stdout.buffer.write((result + '\n').encode('utf-8'))
    except (ValueError, OSError) as exc:
        cli.exit(2, f'Could not complete review: {exc}\n')


if __name__ == '__main__':
    main()
