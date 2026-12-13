"""Artwork Parcel 1.0 | Check SVG image links against the contents of a delivery ZIP."""
# Free for personal and commercial use. AI-assisted development.
import argparse
from collections import Counter
import io
import json
import posixpath
import re
import stat
import sys
from unicodedata import normalize
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile
import zlib

SVG = '{http://www.w3.org/2000/svg}'
XLINK = '{http://www.w3.org/1999/xlink}href'
SCOPE = 'Checks names and listed sizes only. No rendering, extraction or network access.'


def fold(name):
    return normalize('NFC', name).casefold()


def lookup(name, href, files, folded):
    if not href:
        return 'empty link', None
    if href.lower().startswith('data:'):
        return 'inline data, unchecked', None
    if href.startswith('#'):
        return 'internal fragment, unchecked', None
    if href.strip() != href or not href.isprintable() or re.search(r'%(?![0-9a-fA-F]{2})', href):
        return 'ambiguous link', None
    try:
        ref = urlsplit(href)
        path = unquote(ref.path, errors='strict')
    except ValueError:
        return 'ambiguous link', None
    if (ref.scheme or ref.netloc or not path or path.startswith('/') or '\\' in path
            or ref.query or ':' in path or not path.isprintable() or path.endswith('/')
            or re.search(r'%2f|%5c', ref.path, re.I)):
        return 'outside scope', None
    target = posixpath.normpath(posixpath.join(posixpath.dirname(name), path))
    if target == '..' or target.startswith('../'):
        return 'outside parcel', None
    if len(folded.get(fold(target), [])) > 1:
        return 'name collision', target
    if target == name:
        return 'self link', target
    if target in files:
        return 'member listed' if files[target].file_size else 'empty member', target
    if fold(target) in folded:
        return 'case mismatch', target
    return 'missing', target


def inspect(path):
    with ZipFile(path) as z:
        files, folded = {}, {}
        if len(z.infolist()) > 5000:
            raise ValueError('more than 5000 ZIP entries')
        for info in z.infolist():
            name = info.orig_filename
            if (not name or name.startswith('/') or '\\' in name or ':' in name
                    or not name.isprintable() or stat.S_ISLNK(info.external_attr >> 16)
                    or any(s in ('', '.', '..') for s in name.removesuffix('/').split('/'))):
                raise ValueError('unsupported ZIP path or symbolic link: '+repr(name))
            if info.is_dir():
                continue
            if name in files:
                raise ValueError('duplicate ZIP entry: '+repr(name))
            files[name] = info
            folded.setdefault(fold(name), []).append(name)
        svgs = sorted(n for n in files if n.lower().endswith('.svg'))
        if not svgs or sum(files[n].file_size for n in svgs) > 8000000:
            raise ValueError('expected at least one SVG, up to 8 MB combined')
        for name in svgs:
            text = z.read(files[name]).decode('utf-8-sig')
            if '<!DOCTYPE' in text or '<!ENTITY' in text or '\x00' in text:
                raise ValueError(f'{name}: unsupported XML declaration or encoding')
            try:
                tree = ET.fromstring(text)
            except ET.ParseError as exc:
                raise ValueError(f'{name}: {exc}') from exc
            if tree.tag != SVG+'svg' or any('{http://www.w3.org/XML/1998/namespace}base' in el.attrib for el in tree.iter()):
                raise ValueError(f'{name}: expected SVG namespace without xml:base')
            if len(folded[fold(name)]) > 1:
                raise ValueError(f'{name}: ambiguous SVG filename')
            count = 0
            for count, el in enumerate(tree.iter(SVG+'image'), 1):
                href = el.get('href', el.get(XLINK, ''))
                state, target = lookup(name, href, files, folded)
                if 'href' in el.attrib and XLINK in el.attrib and el.get(XLINK) != href:
                    state = 'conflicting href attributes'
                yield dict(svg=name, image=count, status=state, target=target,
                           matches=folded.get(fold(target), [])[:5] if target else [])
            if not count:
                yield dict(svg=name, image=None, status='no image elements', target=None, matches=[])


def demo():
    memory = io.BytesIO()
    with ZipFile(memory, 'w') as z:
        z.writestr('img/Bay View.png', b'illustrative entry only')
        z.writestr('art/poster.svg', """<svg xmlns="http://www.w3.org/2000/svg"
         xmlns:xlink="http://www.w3.org/1999/xlink">
         <image href="../img/Bay%20View.png"/>
         <image xlink:href="../img/bay%20view.png"/>
         <image href="../img/logo.png"/>
        </svg>""")
    memory.seek(0)
    return memory


def main():
    cli = argparse.ArgumentParser(description=__doc__, epilog=SCOPE)
    cli.add_argument('archive', nargs='?', help='trusted delivery ZIP')
    cli.add_argument('--demo', action='store_true', help='try the built-in three-link example')
    cli.add_argument('--json', action='store_true', help='print structured details')
    args = cli.parse_args()
    if args.demo == bool(args.archive):
        cli.error('choose a ZIP file or --demo')
    try:
        rows = []
        for row in inspect(demo() if args.demo else args.archive):
            if len(rows) >= 20000:
                raise ValueError('more than 20000 report rows')
            rows.append(row)
    except (BadZipFile, OSError, RuntimeError, ValueError, EOFError, zlib.error, LookupError) as err:
        cli.exit(2, ascii(str(err))+'\n')
    counts = Counter(r['status'] for r in rows)
    flagged = len(rows) - counts['member listed'] - counts['no image elements']
    total = len(rows) - counts['no image elements']
    if args.json:
        print(json.dumps(dict(scope=SCOPE, images=total, review=flagged, counts=counts, rows=rows), indent=2))
    else:
        print(f'Artwork Parcel | {total} image elements | {flagged} to review')
        print(SCOPE)
        for r in rows:
            label = ascii(r['svg']) + (f" #{r['image']}" if r['image'] else '')
            print(label, r['status'], ascii(r['target']) if r['target'] else '', sep=' | ')
            if r['status'] in ('case mismatch', 'name collision'):
                print('  ZIP names:', ascii(r['matches']))
        if not total:
            print('No SVG image links to assess.')
    return int(bool(flagged or not total))


if __name__ == '__main__':
    sys.exit(main())
