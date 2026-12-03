"""Tile Tally 1.0 | Count tile placements in one Tiled JSON map.

python tile_tally.py path/to/map.tmj
python tile_tally.py --demo

Prints a JSON report sorted from least to most used. Each row gives the tileset
reference, local ID, tile-layer placements, tile-object placements and total.
Includes hidden layers, nested groups, finite grids and infinite chunks.
Flip/rotation flags do not change the counted tile. Empty cells are omitted.
Counts explicit placements only. Unplaced artwork and animation dependencies
are outside the report. Tileset artwork is never opened or modified.
Use JSON tile arrays (CSV layer format in Tiled). For template instances,
detach templates on a copy before export. Python 3.8+, standard library.
Free for personal and commercial use. AI-assisted development.
"""
import argparse
from bisect import bisect_right
from collections import Counter
import json
from pathlib import Path
import sys


def natural(value, label):
    if type(value) is not int or value < 0:
        raise ValueError(f"Invalid {label}: expected a nonnegative integer.")
    return value


def tally(doc):
    if doc.get("type") != "map":
        raise ValueError("Expected a Tiled JSON map.")
    sets = sorted(doc["tilesets"], key=lambda item: natural(item["firstgid"], "firstgid"))
    starts = [item["firstgid"] for item in sets]
    if any(not 1 <= start <= 0x0fffffff for start in starts) or len(starts) != len(set(starts)):
        raise ValueError("Invalid or repeated tileset firstgid.")
    cells, objects = Counter(), Counter()

    def add(raw, counts):
        if type(raw) is not int or not 0 <= raw <= 0xffffffff:
            raise ValueError("Tile IDs must be unsigned 32-bit integers.")
        if raw == 0:
            return
        gid = raw & 0x0fffffff
        index = bisect_right(starts, gid) - 1
        if index < 0:
            raise ValueError(f"No tileset for global tile ID {gid}.")
        counts[index, gid - starts[index]] += 1

    def walk(layers):
        if not isinstance(layers, list):
            raise ValueError("Expected a list of layers.")
        for layer in layers:
            kind = layer["type"]
            if kind == "group":
                walk(layer["layers"])
            elif kind == "tilelayer":
                blocks = layer.get("chunks", [layer])
                if not isinstance(blocks, list):
                    raise ValueError("Expected a list of chunks.")
                for block in blocks:
                    values = block["data"]
                    if not isinstance(values, list):
                        raise ValueError("Export tile data as arrays (CSV layer format).")
                    size = natural(block["width"], "width") * natural(block["height"], "height")
                    if len(values) != size:
                        raise ValueError("Tile count does not match layer or chunk dimensions.")
                    for gid in values:
                        add(gid, cells)
            elif kind == "objectgroup":
                for obj in layer["objects"]:
                    if "template" in obj:
                        raise ValueError("Detach object templates on a copy before export.")
                    if "gid" in obj:
                        add(obj["gid"], objects)
            elif kind != "imagelayer":
                raise ValueError(f"Unknown layer type: {kind}")
    walk(doc["layers"])
    totals = cells + objects
    rows = []
    for key in sorted(totals, key=lambda k: (totals[k], k)):
        index, local = key
        item = sets[index]
        rows.append(dict(tileset=item.get("source", item.get("name", "(embedded)")),
                         firstgid=starts[index], local_id=local, cells=cells[key],
                         objects=objects[key], total=totals[key]))
    return dict(placements=sum(totals.values()), distinct_placed_tiles=len(rows), tiles=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("map", nargs="?", type=Path)
    source.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    try:
        if args.demo:
            doc = dict(type="map", tilesets=[dict(firstgid=1, name="Quay")],
                       layers=[dict(type="tilelayer", width=3, height=2,
                                    data=[1, 1, 0, 0x80000001, 2, 0]),
                               dict(type="objectgroup", objects=[dict(gid=2)])])
        else:
            doc = json.loads(args.map.read_text(encoding="utf-8-sig"))
        print(json.dumps(tally(doc), indent=2))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError) as exc:
        parser.exit(2, f"Could not count placements: {exc}\n")


if __name__ == "__main__":
    main()
