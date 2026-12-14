"""Stem Delta 1.0 | Compare two complete flat folders of PCM WAV exports."""
import argparse
from contextlib import ExitStack
import json
from pathlib import Path
from struct import unpack, error as StructError
import sys
from tempfile import TemporaryDirectory
from unicodedata import normalize
import wave


PCM = bytes.fromhex("01000000 0000 1000 8000 00aa00389b71")


def layout(f):
    size = f.seek(0, 2)
    f.seek(0)
    if size < 12:
        raise ValueError('short header')
    riff, n, kind = unpack('<4sI4s', f.read(12))
    if riff != b'RIFF' or kind != b'WAVE' or size != n + 8:
        raise ValueError('check RIFF size or format')
    fmt = data = None
    chunks = 0
    while f.tell() < size:
        chunks += 1
        if chunks > 100000:
            raise ValueError('too many chunks')
        if size - f.tell() < 8:
            raise ValueError('short chunk header')
        tag, count = unpack('<4sI', f.read(8))
        start = f.tell()
        stop = start + count
        if stop > size:
            raise ValueError('truncated chunk')
        if tag == b'fmt ':
            if fmt is not None or count < 16:
                raise ValueError('invalid format chunk')
            enc, ch, rate, speed, align, bits = unpack('<HHIIHH', f.read(16))
            if enc == 65534 and count == 40:
                extra, valid, mask, guid = unpack('<HHI16s', f.read(24))
                if (extra != 22 or valid != bits or guid != PCM
                        or mask not in (0, 4 if ch == 1 else 3)):
                    raise ValueError('unsupported extensible format or channel mask')
            elif enc != 1 or count not in (16, 18) or (count == 18 and f.read(2) != bytes(2)):
                raise ValueError('expected integer PCM')
            if bits not in (8, 16, 24, 32) or ch not in (1, 2):
                raise ValueError('need standard mono or stereo integer PCM')
            if not rate or align != ch * (bits // 8) or speed != rate * align:
                raise ValueError('inconsistent PCM layout')
            fmt = (rate, ch, bits)
        elif tag == b'data':
            if not fmt or data or not count or count % align:
                raise ValueError('invalid frame data')
            data = (start, count // align)
        elif tag == b'LIST' and count >= 4 and f.read(4) == b'wavl':
            raise ValueError('segmented audio unsupported')
        # Some PCM writers omit the final pad byte for an odd data size.
        f.seek(stop)
        if count % 2 and stop < size and f.read(1) != bytes(1):
            raise ValueError('bad chunk padding')
    if not data:
        raise ValueError('missing data')
    f.seek(data[0])
    return fmt + (data[1],)


def compare(a, b):
    with ExitStack() as stack:
        left, right = [stack.enter_context(p.open('rb')) for p in (a, b)]
        x, y = layout(left), layout(right)
        if x != y:
            return dict(state='layout changed', before=x, after=y)
        rate, ch, bits, frames = x
        step = ch * (bits // 8)
        first = last = None
        for offset in range(0, frames, 16384):
            count = min(16384, frames - offset) * step
            u, v = left.read(count), right.read(count)
            if len(u) != count or len(v) != count:
                raise ValueError('unexpected end of audio')
            if u == v:
                continue
            if first is None:
                first = offset + next(i for i in range(count) if u[i] != v[i]) // step
            last = offset + next(i for i in range(count - 1, -1, -1) if u[i] != v[i]) // step
        if first is None:
            return dict(state='same PCM')
        return dict(state='changed PCM', first_frame=first, last_frame=last, rate=rate)


def inventory(folder):
    entries = {}
    for p in folder.iterdir():
        if p.suffix.lower() != '.wav':
            continue
        if p.is_symlink() or not p.is_file():
            raise ValueError('need ordinary WAV files')
        info = p.stat()
        entries[p.name] = (info.st_dev, info.st_ino, info.st_size,
                           info.st_mtime_ns, info.st_ctime_ns)
    if not entries:
        raise ValueError('no WAV files in ' + repr(str(folder)))
    return entries


def audit(old, new):
    if old.samefile(new):
        raise ValueError('select two different folders')
    a, b = inventory(old), inventory(new)
    seen = {}
    rows = []
    for name in sorted(a.keys() | b.keys()):
        key = normalize('NFC', name.casefold())
        if key in seen:
            raise ValueError(f'ambiguous names {seen[key]!r} and {name!r}, use consistent spelling')
        seen[key] = name
        if name not in a:
            result = dict(state='new name')
        elif name not in b:
            result = dict(state='missing name')
        else:
            try:
                result = compare(old / name, new / name)
            except (ValueError, OSError, StructError) as exc:
                result = dict(state='unreadable', reason=str(exc))
        rows.append(dict(name=name, **result))
    if inventory(old) != a or inventory(new) != b:
        raise ValueError('folder contents changed during comparison, retry after export finishes')
    return rows


def demo():
    with TemporaryDirectory() as root:
        a, b = Path(root) / 'before', Path(root) / 'after'
        a.mkdir()
        b.mkdir()
        for folder in (a, b):
            for name in ['Drums', 'Vocal', 'Guide' if folder == a else 'Harmony']:
                audio = bytearray(16000)
                if folder == b and name == 'Vocal':
                    audio[4000:8000] = b'\x10\x00' * 2000
                with wave.open(str(folder / (name + '.wav')), 'wb') as f:
                    f.setparams((1, 2, 8000, 0, 'NONE', 'NONE'))
                    f.writeframes(audio)
        return audit(a, b)


def describe(layout_info):
    rate, channels, bits, frames = layout_info
    return f'{rate} Hz, {channels} ch, {bits} bit, {frames} frames'


def report(rows):
    same = sum(r['state'] == 'same PCM' for r in rows)
    print(f'Stem Delta 1.0 | {len(rows)} names | {same} same PCM | {len(rows)-same} to review')
    for r in rows:
        print(f"{r['state']:15} {r['name']!r}")
        if r['state'] == 'changed PCM':
            start, last, rate = r['first_frame'], r['last_frame'], r['rate']
            print(f'  Frames {start} to {last} inclusive at {rate} Hz')
            print(f'  Review from {start/rate:.6f} s to {(last+1)/rate:.6f} s (end excluded)')
        if r['state'] == 'layout changed':
            print('  Before', describe(r['before']))
            print('  After ', describe(r['after']))
        if 'reason' in r:
            print(' ', repr(r['reason']))
    print('Check renamed files, timing metadata and alignment separately.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('old', type=Path, nargs='?', help='previous full export')
    parser.add_argument('new', type=Path, nargs='?', help='revised full export')
    parser.add_argument('--json', action='store_true', help='print machine-readable results')
    parser.add_argument('--demo', action='store_true', help='compare temporary example files')
    args = parser.parse_args()
    try:
        if args.demo and args.old is None:
            rows = demo()
        elif not args.demo and args.old and args.new:
            rows = audit(args.old, args.new)
        else:
            parser.error('use --demo alone or give two export folders')
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        report(rows)
    return int(any(r['state'] == 'unreadable' for r in rows))


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='backslashreplace')
    sys.exit(main())
