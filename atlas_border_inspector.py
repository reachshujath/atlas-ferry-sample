"""Atlas Border Inspector 1.0 | Check edge extrusion on a rectangular PNG sheet.

Install Python 3.9+ and Pillow. Examples:
  python atlas_border_inspector.py sheet.png 16 16
  python atlas_border_inspector.py sheet.png 16 16 --border 2
  python atlas_border_inspector.py --demo

Supply the playable tile width and height, excluding padding. Auto mode tests
1 through 8 pixels of symmetric extrusion. A match requires a complete grid
and exact RGBA copies on every side and corner. This model assumes no extra
gutters, cropped final rows, or packed/rotated sprites. Uniform artwork can
match multiple layouts. Check your intended grid before applying the settings.
Exit codes: 0 = one matching layout, 1 = no match, 2 = invalid input,
3 = multiple matches. The script only reads the source image.
Free to use and adapt for personal and commercial games. AI-assisted.
"""
import argparse
from pathlib import Path

from PIL import Image


def inspect_grid(image, tile_width, tile_height, border):
    pitch_x = tile_width + 2 * border
    pitch_y = tile_height + 2 * border
    columns, spare_x = divmod(image.width, pitch_x)
    rows, spare_y = divmod(image.height, pitch_y)
    if spare_x or spare_y or not columns or not rows:
        return None
    pixels = image.load()
    errors = 0
    bad_tiles = 0
    first = None
    for row in range(rows):
        for column in range(columns):
            left = column * pitch_x + border
            top = row * pitch_y + border
            right = left + tile_width - 1
            bottom = top + tile_height - 1
            before = errors
            for y in range(top - border, bottom + border + 1):
                source_y = min(max(y, top), bottom)
                if top <= y <= bottom:
                    bands = (range(left - border, left), range(right + 1, right + border + 1))
                else:
                    bands = (range(left - border, right + border + 1),)
                for band in bands:
                    for x in band:
                        source_x = min(max(x, left), right)
                        if pixels[x, y] != pixels[source_x, source_y]:
                            errors += 1
                            if first is None:
                                first = (row * columns + column, x, y, source_x, source_y)
            if errors > before:
                bad_tiles += 1
    return columns, rows, errors, bad_tiles, first


def demo_sheet():
    # Two 2x2 tiles, each surrounded by one pixel of duplicated edge color.
    image = Image.new("RGBA", (8, 4))
    colors = ["#ed8755", "#ffce80", "#874e65", "#372d4f",
              "#5db8a6", "#ace5ba", "#365773", "#23394f"]
    for i, color in enumerate(colors):
        left = 4 * (i // 4) + 2 * (i % 2)
        top = 2 * ((i % 4) // 2)
        image.paste(color, (left, top, left + 2, top + 2))
    return image


def report(image, w, h, borders):
    matches = 0
    for b in borders:
        result = inspect_grid(image, w, h, b)
        if result is None:
            print(f"Border {b}: sheet dimensions do not fit a whole grid.")
            continue
        cols, rows, count, tiles, first = result
        if count:
            tile, x, y, sx, sy = first
            print(f"Border {b}: {count} incorrect padding pixels across {tiles} tile(s). "
                  f"First: tile {tile}, pixel ({x}, {y}), compare with ({sx}, {sy}).")
        else:
            matches += 1
            print(f"Match: {cols} columns x {rows} rows. Tiled settings: "
                  f"tile {w} x {h}, margin {b}, spacing {2*b}.")
    if matches > 1:
        print("Ambiguous: select the intended grid and rerun with --border.")
        return 3
    return 0 if matches else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sheet", nargs="?", type=Path)
    parser.add_argument("width", nargs="?", type=int)
    parser.add_argument("height", nargs="?", type=int)
    parser.add_argument("--border", type=int, choices=range(1, 17), metavar="1..16")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    if args.demo:
        if any(value is not None for value in (args.sheet, args.width, args.height, args.border)):
            parser.error("Use --demo alone.")
        image = demo_sheet()
        print("Clean sample:")
        report(image, 2, 2, [1])
        image.putpixel((7, 0), (0, 0, 0, 0))
        print("Same sheet with one damaged corner:")
        report(image, 2, 2, [1])
        return 0
    if args.sheet is None or min(args.width or 0, args.height or 0) < 1:
        parser.error("Supply a PNG file and positive tile width and height.")
    try:
        with Image.open(args.sheet, formats=["PNG"]) as source:
            if source.width * source.height > 4_194_304 or source.n_frames != 1:
                parser.error("Use a static PNG of at most 4,194,304 pixels.")
            if source.mode.startswith("I") or source.mode == "F":
                parser.error("Use an 8-bit-per-channel PNG.")
            # Pillow exposes 16-bit RGB/RGBA PNGs as 8-bit after decoding.
            with args.sheet.open("rb") as header:
                header.seek(24)
                if header.read(1) == bytes([16]):
                    parser.error("Use an 8-bit-per-channel PNG.")
            image = source.convert("RGBA")
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        parser.exit(2, f"Could not read PNG: {exc}\n")
    return report(image, args.width, args.height, [args.border] if args.border else range(1, 9))


if __name__ == "__main__":
    raise SystemExit(main())
