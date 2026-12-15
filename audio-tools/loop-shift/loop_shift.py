"""Loop Shift 1.0 | Find one fixed-length loop across aligned PCM16 WAV stems."""
import argparse
from array import array
import io
import json
import math
import struct
import sys
import wave

BUDGET = 64 * 1024 * 1024


def read_stem(stream):
    data = stream.read(BUDGET+1)
    if len(data) > BUDGET or data[:4] != b'RIFF' or data[8:12] != b'WAVE':
        raise ValueError("Expected a RIFF WAV within 64 MiB")
    if int.from_bytes(data[4:8],'little')+8 != len(data):
        raise ValueError('RIFF size mismatch')
    pos, fmt, raw = 12, None, None
    while pos < len(data):
        if pos+8 > len(data):
            raise ValueError('Partial chunk header')
        tag, size = struct.unpack_from('<4sI',data,pos)
        pos += 8
        end = pos + size
        if end + size%2 > len(data):
            raise ValueError('Truncated chunk or missing pad')
        if tag == b'fmt ':
            if fmt or size not in (16,18) or (size==18 and data[pos+16:end]!=b'\0\0'):
                raise ValueError('Expected one standard PCM format chunk')
            fmt = struct.unpack_from('<HHIIHH',data,pos)
        if tag == b'data':
            if not fmt or raw is not None:
                raise ValueError('Expected one data chunk after format')
            raw = memoryview(data)[pos:end]
        pos = end + size%2
    if raw is None:
        raise ValueError('Missing audio')
    codec, channels, rate, speed, block, bits = fmt
    if (codec!=1 or channels not in (1,2) or bits!=16 or block!=2*channels
            or not 8000<=rate<=192000 or speed!=rate*block):
        raise ValueError('Use standard mono or stereo PCM16 WAV at 8-192 kHz')
    if len(raw)%block or not 4<=len(raw)//block<=6000000:
        raise ValueError('Expected 4 to 6000000 complete frames')
    samples = array('h')
    samples.frombytes(raw)
    if sys.byteorder == 'big':
        samples.byteswap()
    return rate, tuple(samples[i::channels] for i in range(channels))


def suggest(stems, start, stop, radius):
    if not 1 <= len(stems) <= 8:
        raise ValueError('Use one to eight stems')
    rate = stems[0][0]
    if any(r != rate or len(channels) not in (1,2) for r,channels in stems):
        raise ValueError('Check rates and channels')
    tracks = [(i,c,a) for i,(_,channels) in enumerate(stems,1)
              for c,a in enumerate(channels,1)]
    frames = len(tracks[0][2])
    if any(len(a)!=frames for _,_,a in tracks):
        raise ValueError('Use equal-length stems')
    if any(type(v) is not int for v in (start,stop,radius)):
        raise ValueError('Use integer frame positions')
    if not (0<=start and start+4<=stop<=frames and 0<=radius<=8192):
        raise ValueError('Check range or radius')

    def measure(offset):
        left, right = start+offset, stop+offset-1
        stats = []
        for i,c,a in tracks:
            step = a[left]-a[right]
            before = a[right]-a[right-1]
            after = a[left+1]-a[left]
            error = max(abs(step-before),abs(after-step))
            stats.append(dict(stem=i,channel=c,step=step,error=error))
        return dict(start=left,stop=right+1,shift=offset,channels=stats,
                    worst=max(s['error'] for s in stats))

    lo, hi = max(-radius,-start), min(radius, frames-stop)
    best = min((measure(d) for d in range(lo,hi+1)),
               key=lambda m:(m['worst'],abs(m['shift']),m['shift']))
    return dict(rate=rate,length=stop-start,candidates=hi-lo+1,
                original=measure(0),suggestion=best)


def demo():
    rate = 48000
    tone = [round(6000*math.sin(math.tau*220*i/rate)) for i in range(rate+1)]
    pad = [round(3500*math.sin(math.tau*330*i/rate)) for i in range(rate+1)]
    tone[0] += 10000
    pad[-1] += 300
    return [(rate,(tone,)),(rate,(pad,))]


def preview(path, stems, result):
    n, rate = result['length'], result['rate']
    if n > rate*10:
        raise ValueError('Preview supports loops up to 10 seconds. Omit --preview for longer loops.')
    if not path.lower().endswith('.wav'):
        raise ValueError('Choose a new .wav preview filename')
    count = max(len(ch) for _,ch in stems)
    blocks = []
    for label in ('original','suggestion'):
        item = result[label]
        mixed = array('h')
        for i in range(item['start'],item['stop']):
            for c in range(count):
                mixed.append(round(sum(ch[c%len(ch)][i] for _,ch in stems)/len(stems)))
        if sys.byteorder == 'big':
            mixed.byteswap()
        blocks.append(mixed.tobytes())
    with open(path,'xb') as file, wave.open(file,'wb') as out:
        out.setparams((count,2,rate,0,'NONE','NONE'))
        for j, block in enumerate(blocks):
            if j:
                out.writeframesraw(bytes(2*count*(rate//2)))
            for _ in range(3):
                out.writeframesraw(block)


def main():
    p = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('files',nargs='*',help='Aligned PCM16 WAV files in stem order')
    p.add_argument('--start',type=int,help='First frame, zero based')
    p.add_argument('--stop',type=int,help='First frame after the loop')
    p.add_argument('--radius',type=int,help='Search this many frames on each side (default 128)')
    p.add_argument('--preview',help='Create a new comparison WAV')
    p.add_argument('--demo',action='store_true')
    p.add_argument('--json',action='store_true')
    a = p.parse_args()
    try:
        if a.demo:
            if a.files or any(x is not None for x in (a.start,a.stop,a.radius)):
                p.error('Use --demo alone or with --preview and/or --json')
            stems = demo()
            r = suggest(stems,0,48000,1)
        else:
            if not 1<=len(a.files)<=8 or None in (a.start,a.stop):
                p.error('Supply --start, --stop and 1 to 8 files')
            stems, remaining = [], BUDGET
            for index, name in enumerate(a.files,1):
                with open(name,'rb') as f:
                    data = f.read(remaining+1)
                remaining -= len(data)
                if remaining < 0:
                    raise ValueError('Total input exceeds 64 MiB')
                try:
                    stems.append(read_stem(io.BytesIO(data)))
                except ValueError as exc:
                    raise ValueError(f'Stem {index}: {exc}') from exc
            r = suggest(stems,a.start,a.stop,128 if a.radius is None else a.radius)
        old, new = r['original'], r['suggestion']
        changes = list(zip(old['channels'],new['channels']))
        r['worse'] = [[v['stem'],v['channel']] for u,v in changes if v['error']>u['error']]
        r['status'] = ('no alternative' if r['candidates']==1 else
                       'unchanged' if not new['shift'] else 'audition shift')
        if a.preview:
            preview(a.preview,stems,r)
        r['preview_written'] = bool(a.preview)
    except (OSError,ValueError,wave.Error) as exc:
        p.error(ascii(str(exc)))
    if a.json:
        print(json.dumps(r))
        return
    print('{rate} Hz | {length} frames | {candidates} positions | {status}'.format(**r))
    for title, m in [('Original',old),('Suggested',new)]:
        print(title,'[{start}, {stop}) | shift {shift:+d} | worst error {worst}'.format(**m))
    for u,v in changes:
        flag = '  WORSE' if v['error']>u['error'] else ''
        print(f"Stem {v['stem']} channel {v['channel']} | error {u['error']} -> {v['error']}{flag}")
    if a.preview:
        print('Preview saved. Original x3, half-second gap, suggestion x3.')
    print('Audition each stem and the mix. Lower error does not guarantee a clean loop.')


if __name__ == '__main__':
    main()
