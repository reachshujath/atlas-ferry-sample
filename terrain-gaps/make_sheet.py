"""Optional original practice artwork for practice.tsj. Run in the same folder."""
from pathlib import Path
from struct import pack
from zlib import crc32,compress


def chunk(tag,data):
    return pack('>I',len(data))+tag+data+pack('>I',crc32(tag+data))


def pixel(x,y):
    i=(y//16)*4+x//16
    u,v=x%16,y%16
    road=(6<=u<10 and ((i&8 and v<10) or (i&2 and v>=6)) or
          6<=v<10 and ((i&4 and u>=6) or (i&1 and u<10)))
    return bytes((204,136,0) if road else (17,153,136))


if __name__=='__main__':
    raw=b''.join(b'\0'+b''.join(pixel(x,y) for x in range(64)) for y in range(64))
    png=(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',pack('>IIBBBBB',64,64,8,2,0,0,0))
         +chunk(b'IDAT',compress(raw))+chunk(b'IEND',b''))
    with Path('practice.png').open('xb') as out:out.write(png)
