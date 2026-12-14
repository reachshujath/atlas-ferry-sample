"""Subtitle Coverage 1.0. Compare active time in two SubRip tracks offline."""
import json
import re
import sys
from pathlib import Path

STAMP = r'([0-9]{2}):([0-5][0-9]):([0-5][0-9]),([0-9]{3})'
RANGE = re.compile(STAMP + r'[ \t]+-->[ \t]+' + STAMP)


def millis(fields):
    h, m, s, ms = map(int, fields)
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def parse(text):
    text = text.removeprefix('\ufeff').replace('\r\n','\n').replace('\r','\n').strip()
    if not text or '\0' in text:
        raise ValueError('empty or unsupported input')
    intervals = []
    for n, block in enumerate(re.split(r'\n(?:[ \t]*\n)+', text),1):
        lines = block.split('\n')
        match = RANGE.fullmatch(lines[1].strip()) if len(lines)>2 else None
        if (not match or not re.fullmatch('[0-9]{1,9}', lines[0].strip())
                or not any(x.strip() for x in lines[2:]) or any('-->' in x for x in lines[2:])):
            raise ValueError(f'check numbering, text, timestamp and blank lines at block {n}')
        start, end = millis(match.groups()[:4]), millis(match.groups()[4:])
        if start >= end:
            raise ValueError(f'nonpositive duration in block {n}')
        intervals.append((start,end))
        if n>50000:
            raise ValueError('more than 50000 cues')
    return intervals


def union(track):
    merged = []
    for a,b in sorted(track):
        if merged and a<=merged[-1][1]:
            merged[-1]=(merged[-1][0],max(merged[-1][1],b))
        else:
            merged.append((a,b))
    return merged


def difference(left,right):
    j=0
    for a,b in left:
        while j<len(right) and right[j][1]<=a:
            j+=1
        while j<len(right) and right[j][0]<b:
            u,v=right[j]
            if a<u:
                yield (a,u)
            a=max(a,v)
            if a>=b:
                break
            j+=1
        if a<b:
            yield (a,b)


def review(first,second):
    a,b=union(first),union(second)
    def detail(x,y):
        windows=list(difference(x,y))
        return dict(active_ms=sum(v-u for u,v in x),
                    exclusive_ms=sum(v-u for u,v in windows), windows_ms=windows)
    return dict(first_only=detail(a,b),second_only=detail(b,a))


def read(path):
    if not Path(path).is_file():
        raise ValueError("choose a regular file")
    with Path(path).open('rb') as f:
        data=f.read(8*1024*1024+1)
    if len(data)>8*1024*1024:
        raise ValueError('file exceeds 8 MiB')
    return parse(data.decode('utf-8-sig'))


DEMO_A = """1
00:00:01,000 --> 00:00:04,000
First idea

2
00:00:05,000 --> 00:00:07,000
Second idea"""

DEMO_B = """4
00:00:01,000 --> 00:00:02,500
Beginning

5
00:00:02,500 --> 00:00:04,000
End

6
00:00:05,800 --> 00:00:07,090
Next"""


def stamp(ms):
    total, part = divmod(ms, 1000)
    minutes, sec = divmod(total, 60)
    hours, minute = divmod(minutes, 60)
    return f'{hours:02}:{minute:02}:{sec:02},{part:03}'


def report(first, second, minimum):
    result = review(first, second)
    warnings = []
    for side, track in [('first_only', first), ('second_only', second)]:
        row = result[side]
        windows = row['windows_ms']
        shown = [(a,b) for a,b in windows if b-a >= minimum]
        row.update(cues=len(track), windows_ms=shown, total_windows=len(windows),
                   hidden=len(windows)-len(shown))
        label = side.split('_')[0].capitalize()
        if any(x[0] > y[0] for x,y in zip(track,track[1:])):
            warnings.append(label + ' track has out-of-order starts. Sorted for comparison.')
        if sum(b-a for a,b in track) > row['active_ms']:
            warnings.append(label + ' track has overlapping cues. Shared time counted once.')
    a, b = result['first_only'], result['second_only']
    shared = a['active_ms'] - a['exclusive_ms']
    if not shared:
        warnings.append('No overlap. Check media versions, offsets and time bases.')
    if first == second:
        warnings.append('Identical timing sequences. Check file selection. Text is ignored.')
    elif not (a['exclusive_ms'] or b['exclusive_ms']):
        warnings.append('Same coverage despite different cue sequences.')
    result.update(shared_ms=shared, minimum_ms=minimum, warnings=warnings,
                  scope='Timing only. Review the media before inferring missing dialogue.')
    return result


def render(data):
    print(data['scope'])
    print('Shared time', data['shared_ms'], 'ms | Minimum shown', data['minimum_ms'], 'ms')
    for warning in data['warnings']:
        print('WARNING -', warning)
    rows = []
    for side in ('first_only','second_only'):
        item = data[side]
        label = side.replace('_',' ').upper()
        print(f"{label} | {item['exclusive_ms']} ms across {item['total_windows']} windows "
              f"({item['hidden']} hidden) | track has {item['cues']} cues, {item['active_ms']} ms active")
        rows.extend((a,b,label) for a,b in item['windows_ms'])
    for a,b,label in sorted(rows):
        print(f'{stamp(a)} --> {stamp(b)} | {label} | {b-a} ms')
    if not rows:
        print('No windows meet the display threshold.')


USAGE = 'python subtitle_coverage.py (--demo | first.srt second.srt) [--min-ms 250] [--json]'


def main(args):
    if args in (['-h'], ['--help']):
        print(USAGE)
        return 0
    stage = 'arguments'
    try:
        raw = '--json' in args
        if raw:
            args.remove('--json')
        minimum = 1
        if '--min-ms' in args:
            i = args.index('--min-ms')
            if i+1 >= len(args) or not re.fullmatch('[0-9]{1,9}',args[i+1]):
                raise ValueError('use 1 to 9 decimal digits for --min-ms')
            minimum = int(args[i+1])
            del args[i:i+2]
        if args == ['--demo']:
            first,second = parse(DEMO_A),parse(DEMO_B)
        elif len(args)==2 and all(not x.startswith('-') for x in args):
            stage = 'first track'
            first = read(args[0])
            stage = 'second track'
            second = read(args[1])
        else:
            raise ValueError(USAGE)
        result = report(first,second,minimum)
    except (UnicodeError, OSError):
        print(stage, '- check file access and UTF-8 encoding',file=sys.stderr)
        return 2
    except ValueError as exc:
        print(stage, '-', exc,file=sys.stderr)
        return 2
    if raw:
        print(json.dumps(result))
    else:
        render(result)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
