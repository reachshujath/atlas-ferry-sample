"""Note Return 1.0 | Trace marked footnotes in sibling XHTML source files."""
# Free for personal and commercial use. AI-assisted development.
import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET

TYPE = '{http://www.idpf.org/2007/ops}type'
X = '{http://www.w3.org/1999/xhtml}'
A = X + 'a'
OK = 'direct return found'


def address(file, href):
    if not href or href.strip() != href or href.startswith('/') or re.search(r'%(?![0-9a-fA-F]{2})', href):
        return None
    try:
        part = urlsplit(href)
        if part.scheme or part.netloc or part.query or not part.fragment:
            return None
        name = unquote(part.path, errors='strict') or file
        if name.startswith('./'):
            name = name[2:]
        if not name or '/' in name or '\\' in name:
            return None
        return name, unquote(part.fragment, errors='strict')
    except ValueError:
        return None


def marked(a):
    return 'noteref' in a.get(TYPE, '').split() or 'doc-noteref' in a.get('role', '').split()


def parse(name, text):
    if '<!ENTITY' in text or '<!DOCTYPE' in text.replace('<!DOCTYPE html>', '') or '\x00' in text:
        raise ValueError(f'{name}: use plain UTF-8 XHTML without entity declarations or custom DTDs')
    try:
        root = ET.fromstring(text)
    except ET.ParseError as err:
        raise ValueError(f'{name}: {err}') from err
    if root.tag != X + 'html':
        raise ValueError(f'{name}: expected an XHTML html root with its namespace')
    for node in root.iter():
        if node.tag == X + 'base' or '{http://www.w3.org/XML/1998/namespace}base' in node.attrib:
            raise ValueError(f'{name}: base overrides are unsupported')
    return root


def review(documents):
    ids, refs = {}, []
    for file, text in documents:
        root = parse(file, text)
        for node in root.iter():
            if 'id' in node.attrib:
                key = file, node.get('id')
                if not key[1] or any(c.isspace() for c in key[1]) or key in ids:
                    raise ValueError(f'{file}: duplicate or invalid id {key[1]!r}')
                ids[key] = node
            if node.tag == A and marked(node):
                refs.append((file, node))
    if not refs:
        raise ValueError('no XHTML anchors marked epub:type="noteref" or role="doc-noteref"')
    for file, node in refs:
        source = file, node.get('id')
        href = node.get('href', '')
        dest = address(file, href)
        candidates = []
        if not source[1]:
            state = 'reference needs an id on the link itself for this check'
        elif dest is None:
            state = 'unsupported or absent note link'
        elif dest == source:
            state = 'self-reference'
        elif dest not in ids:
            state = 'note target absent from supplied files'
        elif ids[dest].tag in (X+'body', X+'html') or marked(ids[dest]):
            state = 'target is a document container or another reference'
        else:
            links = [a for a in ids[dest].iter(A) if not marked(a)]
            explicit = [a for a in links if 'doc-backlink' in a.get('role','').split()
                        or 'backlink' in a.get(TYPE,'').split()]
            candidates = [a.get('href','') for a in (explicit or links)]
            state = OK if any(address(dest[0], h) == source for h in candidates) else 'check return destination'
        yield dict(source=file, reference=source[1], note=href, candidates=candidates, result=state)


def documents(paths):
    if len({p.resolve().parent for p in paths}) != 1:
        raise ValueError('choose files from a single folder')
    seen = set()
    total = 0
    for p in paths:
        if p.name in seen:
            raise ValueError(f'repeated filename: {p.name}')
        seen.add(p.name)
        if not p.is_file():
            raise ValueError(f'expected a file: {p}')
        size = p.stat().st_size
        total += size
        if size > 2000000 or total > 16000000:
            raise ValueError('limit: 2 MB per file and 16 MB in total')
        yield p.name, p.read_text(encoding='utf-8-sig')


def demo():
    template = '<html xmlns="http://www.w3.org/1999/xhtml"><body>{}</body></html>'
    yield 'chapter.xhtml', template.format(
        '<p>At dawn<a role="doc-noteref" id="r1" href="notes.xhtml#n1">1</a>'
        ' and dusk<a role="doc-noteref" id="r2" href="notes.xhtml#n2">2</a>.</p>')
    yield 'notes.xhtml', template.format(
        '<aside id="n1">First tide. <a href="chapter.xhtml#r1">Return</a></aside>'
        '<aside id="n2">Last tide. <a href="chapter.xhtml#r1">Return</a></aside>')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('files', nargs='*', type=Path, help='chapter and note XHTML files in one directory')
    cli.add_argument('--demo', action='store_true', help='run the built-in crossed-link example')
    cli.add_argument('--json', action='store_true', help='print structured results')
    args = cli.parse_args()
    if args.demo == bool(args.files):
        cli.error('supply XHTML files or use --demo')
    try:
        rows = list(review(demo() if args.demo else documents(args.files)))
    except (ValueError, OSError, RuntimeError) as err:
        cli.exit(2, f'{ascii(str(err))}\n')
    count = sum(r['result'] != OK for r in rows)
    if args.json:
        print(json.dumps(dict(checked=len(rows), review=count, rows=rows), indent=2))
    else:
        print(f'Note Return  |  {len(rows)} marked references  |  {count} to review')
        for r in rows:
            print('  ' + ascii(r['source']+'#'+(r['reference'] or '?')) + ' -> ' + ascii(r['note']) + '  |  ' + r['result'])
            if r['result'] != OK and r['candidates']:
                print('    Links in target:', ascii(r['candidates']))
    return int(bool(count))


if __name__ == '__main__':
    sys.exit(main())
