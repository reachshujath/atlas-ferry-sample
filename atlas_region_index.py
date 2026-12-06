#!/usr/bin/env python3
"""Atlas Region Index 1.0. Export sprite rectangles from a single-sheet Tiled TSJ.
Free to use and adapt for personal and commercial projects. AI-assisted development.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

DEMO = dict(type="tileset", image="harbor.png", tilewidth=8, tileheight=6,
            columns=3, tilecount=5, margin=2, spacing=1, imagewidth=30, imageheight=17)


def integer(data, field, minimum, default=None):
    value = data.get(field, default)
    if type(value) is not int or value < minimum:
        raise ValueError(f"{field} must be an integer of at least {minimum}")
    return value


class Grid:
    def __init__(self, data):
        if not isinstance(data, dict) or data.get("type", "tileset") != "tileset":
            raise ValueError("Choose a standalone JSON tileset (.tsj)")
        if not isinstance(data.get("image"), str) or not data["image"].strip():
            raise ValueError("A single shared tileset image is required")
        self.width = integer(data, "tilewidth", 1)
        self.height = integer(data, "tileheight", 1)
        self.columns = integer(data, "columns", 1)
        self.count = integer(data, "tilecount", 1)
        self.margin = integer(data, "margin", 0, 0)
        spacing = integer(data, "spacing", 0, 0)
        self.dx = self.width + spacing
        self.dy = self.height + spacing
        right = self.region(min(self.columns, self.count) - 1)[1] + self.width
        bottom = self.region(self.count - 1)[2] + self.height
        if right > integer(data, "imagewidth", 1) or bottom > integer(data, "imageheight", 1):
            raise ValueError("Declared tile rectangles extend beyond the declared image")

    def region(self, tile_id):
        row, col = divmod(tile_id, self.columns)
        return (tile_id, self.margin + col * self.dx, self.margin + row * self.dy,
                self.width, self.height)

    def lookup(self, x, y):
        col, within_x = divmod(x - self.margin, self.dx)
        row, within_y = divmod(y - self.margin, self.dy)
        tile_id = row * self.columns + col
        if (row < 0 or not 0 <= col < self.columns or tile_id >= self.count
                or within_x >= self.width or within_y >= self.height):
            return None
        return tile_id


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("tileset", type=Path, nargs="?", help="standalone .tsj/.json tileset")
    source.add_argument("--demo", action="store_true", help="try a five-tile padded sheet")
    parser.add_argument("--pixel", type=int, nargs=2, metavar=("X", "Y"),
                        help="report only the region containing this top-left-origin pixel")
    args = parser.parse_args()
    try:
        data = DEMO if args.demo else json.loads(args.tileset.read_text(encoding="utf-8-sig"))
        grid = Grid(data)
        if args.pixel is None:
            ids = range(grid.count)
        else:
            match = grid.lookup(*args.pixel)
            if match is None:
                print("No tile at this pixel.", file=sys.stderr)
                return 1
            ids = [match]
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(("local_id", "x", "y", "width", "height"))
        writer.writerows(grid.region(tile_id) for tile_id in ids)
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(2, f"Could not export regions: {exc}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
