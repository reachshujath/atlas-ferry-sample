"""Inspect a Tiled global tile value and map source corners to destinations."""
from bisect import bisect_right

LIMIT=1<<28


def boundaries(starts):
    if (not isinstance(starts,list) or not 1<=len(starts)<=256 or
            any(type(n)!=int or not 1<=n<LIMIT for n in starts) or
            starts[0]!=1 or sorted(set(starts))!=starts):
        raise ValueError('Use increasing positive firstgid values starting at 1')


def compose(starts, index, local, nibble):
    boundaries(starts)
    if type(index)!=int or not 0<=index<len(starts):
        raise ValueError('Invalid zero-based tileset index')
    if type(local)!=int or local<0 or starts[index]+local>=(starts+[LIMIT])[index+1]:
        raise ValueError('Local ID outside supplied firstgid interval')
    if type(nibble)!=int or not 0<=nibble<=15:
        raise ValueError('Expected a four-bit flag value')
    return (nibble<<28) | (starts[index]+local)


def inspect_gid(value,starts,orientation):
    boundaries(starts)
    if type(value)!=int or not -(1<<31)<=value<1<<32:
        raise ValueError('Use a signed or unsigned 32-bit value')
    if orientation not in ('orthogonal','isometric','hexagonal'):
        raise ValueError('Unsupported orientation')
    raw=value & 0xffffffff
    gid=raw & (LIMIT-1)
    flags=raw>>28
    h,v,d,r=[bool(flags & bit) for bit in (8,4,2,1)]
    report=dict(unsigned=raw,signed=raw if raw<1<<31 else raw-(1<<32),
                hex=f'0x{raw:08X}',gid=gid,flag_nibble=flags,orientation=orientation,
                status='candidate' if gid else 'flagged_empty' if flags else 'empty',
                index=None,local=None,horizontal=h,vertical=v,corners=None,
                diagonal=None,rotation_bits_degrees=None,unused_bit29=False)
    if gid:
        index=bisect_right(starts,gid)-1
        report.update(index=index,local=gid-starts[index])
    if orientation=='hexagonal':
        report['rotation_bits_degrees']=60*d+120*r
    else:
        report.update(diagonal=d,unused_bit29=r)
        corners={}
        for x,y in [(0,0),(1,0),(1,1),(0,1)]:
            name='TB'[y]+'LR'[x]
            if d:
                x,y=y,x
            corners[name]='TB'[y^v]+'LR'[x^h]
        report['corners']=corners
    return report


def equivalent(corners):
    # Source and destination corners use clockwise order on a y-down screen.
    ring=['TL','TR','BR','BL']
    for turns in range(4):
        for mirror in (False,True):
            dest=[(i+turns)%4 for i in range(4)]
            if mirror:
                dest=[(1-i)%4 for i in dest]
            if all(corners[name]==ring[j] for name,j in zip(ring,dest)):
                return dict(clockwise_degrees=90*turns,then_horizontal_mirror=mirror)
    raise ValueError('Not a square symmetry')


def explain(value,starts,orientation):
    r=inspect_gid(value,starts,orientation)
    r['firstgid']=starts[r['index']] if r['gid'] else None
    r['equivalent']=equivalent(r['corners']) if r['corners'] and r['gid'] else None
    return r


def describe(r):
    yield f"{r['hex']} | unsigned {r['unsigned']} | signed {r['signed']}"
    yield f"{r['orientation']} | flag bits {r['flag_nibble']:04b} | cleared GID {r['gid']}"
    if not r['gid']:
        yield 'Empty cell' if r['status']=='empty' else 'Flags on an empty cell. Check the source.'
        return
    yield f"Candidate set index {r['index']} | firstgid {r['firstgid']} | local ID {r['local']}"
    yield 'Check that this local ID exists in the tileset.'
    yield f"Horizontal flip {r['horizontal']} | vertical flip {r['vertical']}"
    if r['corners']:
        yield f"Diagonal swap first {r['diagonal']}"
        if r['unused_bit29']:
            yield 'Bit 29 is set. Ignore it for this orientation.'
        yield 'Source to destination: '+', '.join(f'{a}->{b}' for a,b in r['corners'].items())
        eq=r['equivalent']
        yield (f"Square equivalent: rotate {eq['clockwise_degrees']} degrees clockwise"+
               (', then mirror horizontally' if eq['then_horizontal_mirror'] else ''))
    else:
        yield f"Hex rotation bits: {r['rotation_bits_degrees']} degrees clockwise"


def number(token):
    import argparse
    import re
    if re.fullmatch(r'0[xX][A-Fa-f0-9]{1,8}',token):
        return int(token,16)
    if re.fullmatch(r'-?[0-9]{1,10}',token):
        return int(token)
    raise argparse.ArgumentTypeError('Expected decimal or unsigned 0x hexadecimal')


def main():
    import argparse
    import json
    parser=argparse.ArgumentParser(description='Read or reconstruct a Tiled global tile value.')
    modes=parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--inspect',type=number,metavar='VALUE')
    modes.add_argument('--compose',nargs=3,type=number,metavar=('INDEX','LOCAL','FLAGS'))
    parser.add_argument('--starts',required=True,help='comma-separated map firstgid values')
    parser.add_argument('--orientation',choices=['orthogonal','isometric','hexagonal'],
                        default='orthogonal')
    parser.add_argument('--json',action='store_true')
    args=parser.parse_args()
    try:
        if len(args.starts)>3072:
            raise ValueError('Too many characters in --starts')
        starts=[number(x) for x in args.starts.split(',')]
        value=args.inspect if args.compose is None else compose(starts,*args.compose)
        result=explain(value,starts,args.orientation)
    except (ValueError,argparse.ArgumentTypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result,indent=2) if args.json else '\n'.join(describe(result)))


if __name__=='__main__':
    main()
