"""GIF Tile Press 1.0 | Make a looping tile from an animated GIF.

Install Python 3.9+ and Pillow (python -m pip install Pillow).
Run: python gif_tile_press.py lamp.gif lamp.zip
Try: python gif_tile_press.py --demo beacon.zip
Extract both files together. Open tile.tsj in Tiled and paint tile 0.
Each complete GIF frame becomes one tile-sized cell. Positive frame delays
are retained; absent or zero delays use 100 ms. Tiled loops indefinitely.
Maximum 256 frames, 8 million sheet pixels and 4096 pixels per sheet edge.
Free for personal and commercial game development. AI-assisted.
"""
import argparse
import io
import json
import math
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageDraw


def beacon():
    frames = []
    for radius, color in [(2, "#d78054"), (4, "#ffbd64"), (6, "#fff09b")]:
        image = Image.new("RGBA", (24, 24))
        draw = ImageDraw.Draw(image)
        draw.rectangle((8, 12, 15, 21), fill="#45617b")
        draw.rectangle((5, 20, 18, 22), fill="#253747")
        draw.ellipse((11-radius, 9-radius, 11+radius, 9+radius), fill=color)
        frames.append(image)
    return frames, [420, 140, 100]


def read_gif(path):
    frames, delays = [], []
    with Image.open(path, formats=["GIF"]) as source:
        w, h = source.size
        if max(w, h) > 4096:
            raise ValueError("A frame exceeds the 4096 pixel edge limit.")
        for index in range(257):
            try:
                source.seek(index)
            except EOFError:
                break
            if index == 256 or (index + 1) * w * h > 8_000_000:
                raise ValueError("Animation exceeds the frame or pixel limit.")
            frames.append(source.convert("RGBA"))
            delays.append(source.info.get("duration") or 100)
    if len(frames) < 2:
        raise ValueError("Choose a GIF with at least two frames.")
    return frames, delays


def build(frames, delays, name):
    w, h = frames[0].size
    count = len(frames)
    layouts = []
    for cols in range(1, count + 1):
        rows = math.ceil(count / cols)
        width, height = cols * w, rows * h
        if max(width, height) <= 4096 and width * height <= 8_000_000:
            layouts.append((max(width, height), width * height, cols))
    if not layouts:
        raise ValueError("No sheet layout fits the pixel limits.")
    cols = min(layouts)[2]
    sheet = Image.new("RGBA", (cols * w, math.ceil(count / cols) * h))
    for i, frame in enumerate(frames):
        sheet.paste(frame, ((i % cols) * w, (i // cols) * h))
    data = dict(type="tileset", version="1.10", name=name, tilewidth=w,
                tileheight=h, margin=0, spacing=0, columns=cols,
                tilecount=(sheet.height // h) * cols, image="sheet.png",
                imagewidth=sheet.width, imageheight=sheet.height,
                tiles=[dict(id=0, animation=[dict(tileid=i, duration=d)
                                             for i, d in enumerate(delays)])])
    pixels = io.BytesIO()
    sheet.save(pixels, format="PNG")
    archive = io.BytesIO()
    with ZipFile(archive, "w") as target:
        target.writestr("sheet.png", pixels.getvalue())
        target.writestr("tile.tsj", json.dumps(data, indent=2))
    return archive.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--demo", action="store_true", help="Use the original beacon artwork")
    parser.add_argument("input", nargs="?", type=Path, help="Source GIF")
    parser.add_argument("output", type=Path, help="New output ZIP")
    args = parser.parse_args()
    if args.demo == bool(args.input):
        parser.error("Choose a source GIF or --demo.")
    try:
        frames, delays = beacon() if args.demo else read_gif(args.input)
        data = build(frames, delays, "Beacon" if args.demo else args.input.stem)
        with args.output.open("xb") as target:
            target.write(data)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        parser.exit(1, f"Could not create tileset: {exc}\n")
    print(f"{args.output}: {len(frames)} frames, {sum(delays)} ms per loop")


if __name__ == "__main__":
    main()
