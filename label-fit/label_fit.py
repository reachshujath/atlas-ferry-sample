"""Label Fit 1.0. Single-line, native scale, left-origin bitmap label review."""
import csv, io, json, re, sys, unicodedata, shlex
from pathlib import Path


def font(text):
    glyphs, pairs, counts = {}, {}, {}
    info = False
    for line in text.splitlines():
        if len(line)>8192 or '\0' in line:
            raise ValueError('malformed or oversized line')
        parts=line.split()
        if not parts:
            continue
        tag=parts[0]
        if tag=='info':
            if info or [v for v in shlex.split(line) if v.startswith('unicode=')]!=['unicode=1']:
                raise ValueError('need Unicode text BMFont')
            info=True
            continue
        if tag in ('common','page'):
            continue
        if tag not in ('char','chars','kerning','kernings'):
            raise ValueError('unsupported font record')
        fields={}
        for token in parts[1:]:
            key,sep,val=token.partition('=')
            if not sep or key in fields or not re.fullmatch('-?[0-9]{1,9}',val):
                raise ValueError('expected unique integer metrics')
            fields[key]=int(val)
        required={'char':('id','xoffset','width','xadvance'),'kerning':('first','second','amount')}
        if any(k not in fields for k in required.get(tag,('count',))):
            raise ValueError('missing metric or count')
        if tag in ('chars','kernings'):
            if tag in counts:
                raise ValueError('duplicate count')
            counts[tag]=fields['count']
        elif tag=='char':
            code=fields['id']
            if code in glyphs or not 0<=code<=0x10ffff or 0xd800<=code<=0xdfff:
                raise ValueError('bad character ID')
            x,w,dx=fields['xoffset'],fields['width'],fields['xadvance']
            if not (0<=w<=65535 and 0<=dx<=32767 and -32768<=x<=32767):
                raise ValueError('unsupported width or advance')
            if len(glyphs)>=65536:
                raise ValueError('too many glyphs')
            glyphs[code]=(x,w,dx)
        else:
            key=fields['first'],fields['second']
            if key in pairs:
                raise ValueError('duplicate pair')
            if len(pairs)>=100000 or not -32768<=fields['amount']<=32767:
                raise ValueError('too many pairs or invalid adjustment')
            pairs[key]=fields['amount']
    if not info or not glyphs or counts.get('chars')!=len(glyphs) or counts.get('kernings',0)!=len(pairs):
        raise ValueError('incomplete font')
    if any(a not in glyphs or b not in glyphs for a,b in pairs):
        raise ValueError('unknown kerning character')
    return glyphs,pairs


def measure(metrics,text,limit):
    glyphs,pairs=metrics
    if not text or limit<1 or any(ord(c)<32 for c in text):
        raise ValueError('expected single line and positive width')
    missing=sorted(set(map(ord,text))-glyphs.keys())
    if missing:
        return dict(state='unknown',missing=[f'U+{v:04X}' for v in missing])
    pen=left=right=0
    prev=None
    for code in map(ord,text):
        pen+=pairs.get((prev,code),0)
        x,w,dx=glyphs[code]
        if w:
            left=min(left,pen+x)
            right=max(right,pen+x+w)
        pen+=dx
        prev=code
    return dict(state='review' if left<0 or max(right,pen)>limit else 'within model',
                advance=pen,left_spill=-left,right_spill=max(0,right-limit),
                advance_excess=max(0,pen-limit))


DEMO = """info face="Demo" unicode=1
chars count=3
char id=65 xoffset=-1 width=6 xadvance=6
char id=86 xoffset=0 width=8 xadvance=6
char id=32 xoffset=0 width=0 xadvance=3
kernings count=1
kerning first=65 second=86 amount=-2"""
LABELS = 'pixels,text\n10,AV\n8,V\n8,"V "\n9,OK\n'


def read(path, size):
    p=Path(path)
    if not p.is_file():
        raise ValueError('choose a regular file')
    with p.open('rb') as f:
        data=f.read(size+1)
    if len(data)>size:
        raise ValueError('file exceeds size limit')
    return data.decode('utf-8-sig')


def unsupported(text):
    # Restrict the model to a small repertoire with no contextual shaping.
    if any(c in '<>[]{}' for c in text):
        return 'possible markup or placeholder'
    for c in text:
        if unicodedata.category(c)[0] in 'MC' or c in '\u2028\u2029':
            return 'control, combining or special character'
        if not (32<=ord(c)<127 or unicodedata.name(c,'').startswith(('LATIN ','GREEK ','CYRILLIC '))
                or c in '–—…“”‘’«»€£¥₹'):
            return 'outside simple text model'


def check(metrics, source):
    reader=csv.reader(io.StringIO(source,newline=''),strict=True)
    if next(reader,[])!=['pixels','text']:
        raise ValueError('expected header pixels,text')
    rows=[]
    for i,fields in enumerate(reader,2):
        if i>10001:
            raise ValueError('more than 10000 labels')
        if (len(fields)!=2 or not re.fullmatch('[1-9][0-9]{0,5}',fields[0])
                or not 1<=len(fields[1])<=512 or any(c in fields[1] for c in '\r\n\t\0')):
            raise ValueError(f'check width, field count or single-line text in record {i}')
        budget,text=int(fields[0]),fields[1]
        reason=unsupported(text)
        result=dict(state='unknown',reason=reason) if reason else measure(metrics,text,budget)
        rows.append(dict(record=i,pixels=budget,**result))
    if not rows:
        raise ValueError('no labels')
    counts={state:sum(r['state']==state for r in rows) for state in ('review','unknown','within model')}
    return dict(scope='Native pixels, left aligned, pair kerning on. Confirm in engine.',counts=counts,rows=rows)


def show(report):
    print(report['scope'])
    print(' | '.join(f'{k}: {v}' for k,v in report['counts'].items()))
    for r in report['rows'][:100]:
        if 'advance' in r:
            detail=(f"advance {r['advance']} | left spill {r['left_spill']} | "
                    f"right spill {r['right_spill']} | advance excess {r['advance_excess']}")
        else:
            detail=r.get('reason') or 'missing '+', '.join(r['missing'])
        print(f"#{r['record']} | {r['pixels']} px | {r['state']} | {detail}")
    if len(report['rows'])>100:
        print('First 100 records shown. Use --json for all rows.')


USAGE='python label_fit.py (--demo | font.fnt labels.csv) [--json]'


def main(args):
    if args in (['-h'],['--help']):
        print(USAGE)
        return 0
    raw=args[-1:]==['--json']
    args=args[:-1] if raw else args
    demo=args==['--demo']
    if not demo and (len(args)!=2 or any(p.startswith('-') for p in args)):
        print(USAGE,file=sys.stderr)
        return 2
    stage='font'
    try:
        metrics=font(DEMO if demo else read(args[0],16*1024*1024))
        stage='labels'
        report=check(metrics,LABELS if demo else read(args[1],2*1024*1024))
    except (OSError,UnicodeError,csv.Error):
        print(stage,'- check file access, UTF-8 and CSV quoting',file=sys.stderr)
        return 2
    except ValueError as exc:
        print(stage,'-',exc,file=sys.stderr)
        return 2
    if raw:
        json.dump(report,sys.stdout)
        print()
    else:
        show(report)
    return 0


if __name__=='__main__':
    sys.exit(main(sys.argv[1:]))
