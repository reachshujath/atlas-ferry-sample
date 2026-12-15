"""Mono Loss 1.0 | Find stereo passages that lose level in mono. AI-assisted."""
import argparse
import io
import json
from pathlib import Path
import math
import struct
import wave


def measure(raw, floor=-55, threshold=9):
    """One block of little-endian signed stereo PCM16. Loss is positive in dB."""
    if not isinstance(raw, bytes) or not raw or len(raw)%4:
        raise ValueError("Whole stereo frames required")
    if any(type(x) not in (float,int) for x in (floor,threshold)) or not (-96<=floor<=0 and 3.1<=threshold<=100):
        raise ValueError("Check the input floor and loss threshold")
    energy = summed = 0
    for left,right in struct.iter_unpack("<hh",raw):
        energy += left*left + right*right
        summed += (left+right)**2
    frames = len(raw)//4
    if energy==0:
        return dict(state="silent",input_dbfs=None,loss_db=None)
    level = 10*math.log10(energy/(2*frames*32768**2))
    loss = 10*math.log10(2*energy/summed) if summed else None
    if level < floor:
        state = "quiet"
    elif not summed:
        state = "cancelled"
    elif loss >= threshold:
        state = "loss"
    else:
        state = "below_threshold"
    return dict(state=state,input_dbfs=level,loss_db=loss)


def scan(source, window_ms=250, floor=-55, threshold=9):
    if type(window_ms)!=int or not 50<=window_ms<=2000:
        raise ValueError("Use 50 to 2000 ms")
    with wave.open(source,"rb") as stream:
        rate,total = stream.getframerate(),stream.getnframes()
        if stream.getnchannels()!=2 or stream.getsampwidth()!=2 or stream.getcomptype()!="NONE":
            raise ValueError("Expected stereo 16-bit PCM")
        if not 8000<=rate<=192000 or not 1<=total<=min(1800*rate,90000000):
            raise ValueError("Check rate or duration")
        step = (rate*window_ms+500)//1000
        spans = []
        counts = dict(silent=0,quiet=0,cancelled=0,loss=0,below_threshold=0)
        for start in range(0,total,step):
            stop = min(start+step,total)
            raw = stream.readframes(stop-start)
            if len(raw)!=4*(stop-start):
                raise ValueError("Short audio data")
            m = measure(raw,floor,threshold)
            state = m["state"]
            counts[state] += stop-start
            if state not in ("cancelled","loss"):
                continue
            if spans and spans[-1]["end"]==start and spans[-1]["state"]==state:
                spans[-1]["end"] = stop
                if state=="loss":
                    spans[-1]["worst_db"] = max(spans[-1]["worst_db"],m["loss_db"])
            else:
                spans.append(dict(start=start,end=stop,state=state,worst_db=m["loss_db"]))
        return dict(rate=rate,frames=total,window_frames=step,frame_counts=counts,spans=spans)


def validate(stream):
    """Accept a bounded classic RIFF file with one PCM format and one audio chunk."""
    size = stream.seek(0, 2)
    stream.seek(0)
    if not 44 <= size <= 400000000:
        raise ValueError("Expected a WAV file up to 400 MB")
    tag, length, kind = struct.unpack("<4sI4s", stream.read(12))
    if tag != b"RIFF" or kind != b"WAVE" or length+8 != size:
        raise ValueError("Expected an intact RIFF/WAVE file")
    seen_fmt = seen_data = False
    chunks = 0
    while stream.tell() < size:
        chunks += 1
        if chunks > 4096 or size-stream.tell() < 8:
            raise ValueError("Too many chunks or incomplete chunk header")
        name, n = struct.unpack("<4sI", stream.read(8))
        end = stream.tell()+n+(n%2)
        if end > size:
            raise ValueError("Truncated chunk or missing padding")
        if name == b"fmt ":
            if seen_fmt or n not in (16,18):
                raise ValueError("Export as standard 16-bit PCM WAV")
            code, channels, rate, speed, alignment, bits = struct.unpack("<HHIIHH",stream.read(16))
            if (code,channels,speed,alignment,bits)!=(1,2,4*rate,4,16) or (n==18 and stream.read(2)!=bytes(2)):
                raise ValueError("Expected standard stereo 16-bit PCM")
            seen_fmt = True
        elif name == b"data":
            if not seen_fmt or seen_data or not n or n%4:
                raise ValueError("Expected one audio chunk with whole stereo frames after format")
            seen_data = True
        stream.seek(end)
    if not seen_data:
        raise ValueError("Missing audio data")
    stream.seek(0)


def demo():
    buf = io.BytesIO()
    with wave.open(buf,"wb") as out:
        out.setparams((2,2,8000,0,"NONE","not compressed"))
        for polarity in (1,-1,-0.75,0):
            raw = bytearray()
            for i in range(4000):
                left = round(8000*math.sin(2*math.pi*440*i/8000))
                raw.extend(struct.pack("<hh",left,round(left*polarity)))
            out.writeframes(raw)
        out.writeframes(bytes(16000))
    buf.seek(0)
    return buf


def clock(frame,rate):
    minutes,rest = divmod(frame*1000000//rate,60000000)
    return f"{minutes:02}:{rest//1000000:02}.{rest%1000000:06}"


def title(span):
    if span["state"]=="cancelled":
        return "Mono cancellation"
    return f"Mono loss up to {span['worst_db']:.2f} dB"


def show(r):
    hz = r["rate"]
    unit = "region" if len(r["spans"]) == 1 else "regions"
    print(f"Mono Loss | {hz} Hz | {clock(r['frames'],hz)} | {len(r['spans'])} review {unit}")
    print(f"Window {r['window_frames']} frames | Floor {r['floor_dbfs']:g} dBFS | Loss threshold {r['threshold_db']:g} dB")
    print("   ".join(f"{key}: {frames/hz:.6f} s" for key,frames in r["frame_counts"].items()))
    for span in r["spans"]:
        print(clock(span["start"],hz), "to", clock(span["end"],hz), "|", title(span))
    if not r["spans"]:
        print("No active windows met this threshold.")
    print("Listen in stereo and mono. These broad energy checks can miss individual voices.")


def main():
    cli = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    cli.add_argument("wav",nargs="?",type=Path)
    cli.add_argument("--demo",action="store_true",help="scan synthetic stereo sound in memory")
    cli.add_argument("--window-ms",type=int,default=250,help="50 to 2000, default 250")
    cli.add_argument("--floor",type=float,default=-55,help="input dBFS, -96 to 0")
    cli.add_argument("--threshold",type=float,default=9,help="loss in dB, 3.1 to 100")
    cli.add_argument("--json",action="store_true")
    cli.add_argument("--labels",type=Path,help="create a new Audacity .txt file if regions are found")
    args = cli.parse_args()
    if args.demo == bool(args.wav):
        cli.error("Choose a WAV file or --demo")
    if args.labels and args.labels.suffix.lower()!=".txt":
        cli.error("Choose a new .txt filename")
    try:
        if args.wav and not args.wav.is_file():
            raise ValueError("Choose a local WAV file")
        with (demo() if args.demo else args.wav.open("rb")) as source:
            validate(source)
            r = scan(source,args.window_ms,args.floor,args.threshold)
        r.update(floor_dbfs=args.floor,threshold_db=args.threshold,labels_written=0)
        if args.labels and r["spans"]:
            with args.labels.open("x",encoding="utf-8",newline="") as output:
                for s in r["spans"]:
                    output.write(f"{s['start']/r['rate']:.6f}\t{s['end']/r['rate']:.6f}\t{title(s)}\n")
            r["labels_written"] = len(r["spans"])
    except (ValueError, OSError, EOFError, wave.Error, struct.error) as error:
        cli.error(str(error) or "Incomplete WAV")
    if args.json:
        print(json.dumps(r,indent=2,allow_nan=False))
    else:
        show(r)
        if args.labels:
            print("Labels written:",r["labels_written"])
            if not r["labels_written"]:
                print("No file created. Ignore any earlier label file.")


if __name__=="__main__":
    main()
