#!/usr/bin/env python3
"""Grid to C 1.0. Export one finite Tiled layer as a C99 header.
Free to use and adapt for personal and commercial projects. AI-assisted.
"""
import argparse
import json
from pathlib import Path

DEMO = {"type": "map", "tilesets": [{"firstgid": 1, "source": "harbor.tsj"}],
        "layers": [{"id": 1, "type": "tilelayer", "name": "Quay", "width": 3,
                    "height": 2, "data": [1, 2, 0, 0, 3, 1]}]}


def tile_layers(layers):
    if not isinstance(layers, list):
        raise ValueError("Expected a list of layers")
    for layer in layers:
        if not isinstance(layer, dict):
            raise ValueError("Invalid layer record")
        if layer.get("type") == "group":
            yield from tile_layers(layer.get("layers"))
        elif layer.get("type") == "tilelayer":
            yield layer


def render(data, layer_id, name):
    if not isinstance(data, dict) or data.get("type") != "map" or data.get("infinite"):
        raise ValueError("Choose a finite Tiled JSON map")
    sets = data.get("tilesets")
    if not isinstance(sets, list) or len(sets) != 1 or not isinstance(sets[0], dict):
        raise ValueError("Exactly one tileset is supported")
    first = sets[0].get("firstgid")
    if type(first) is not int or not 1 <= first <= 0x0fffffff:
        raise ValueError("Invalid firstgid")
    matches = [layer for layer in tile_layers(data.get("layers")) if layer.get("id") == layer_id]
    if len(matches) != 1:
        raise ValueError("Choose one unique tile-layer ID from --list")
    layer = matches[0]
    width, height = layer.get("width"), layer.get("height")
    cells = layer.get("data")
    if any(type(n) is not int or n < 1 for n in (width, height)):
        raise ValueError("Expected positive layer dimensions")
    if not isinstance(cells, list) or len(cells) != width * height:
        raise ValueError("Expected an uncompressed JSON array matching the layer size")
    values = []
    for gid in cells:
        if type(gid) is not int or gid < 0 or gid >= 2**28 or 0 < gid < first:
            raise ValueError("Invalid or transformed tile. Export supports unflipped tiles only")
        values.append(str(gid - first if gid else -1))
    if not (name.isascii() and name.isalnum() and name[0].isalpha()):
        raise ValueError("Use a symbol suffix starting with a letter followed by letters or digits")
    symbol = "grid_" + name
    guard = symbol + "_header_included"
    rows = ["    {" + ", ".join(values[i:i+width]) + "}," for i in range(0, len(values), width)]
    return "\n".join([f"#ifndef {guard}", f"#define {guard}", "#include <stdint.h>",
                      f"static const int32_t {symbol}[{height}][{width}] = {{", *rows,
                      "};", "#endif", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("map", type=Path, nargs="?")
    inputs.add_argument("--demo", action="store_true")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--list", action="store_true", help="show tile-layer IDs and names")
    action.add_argument("--layer", type=int, help="tile-layer ID")
    parser.add_argument("--name", default="level", help="C symbol suffix (default: level)")
    args = parser.parse_args()
    try:
        data = DEMO if args.demo else json.loads(args.map.read_text(encoding="utf-8-sig"))
        if args.list:
            if not isinstance(data, dict) or data.get("type") != "map":
                raise ValueError("Expected a Tiled map")
            for layer in tile_layers(data.get("layers")):
                print(layer.get("id"), json.dumps(layer.get("name", "")), sep="\t")
        else:
            print(render(data, args.layer, args.name), end="")
    except (ValueError, OSError, RecursionError) as exc:
        parser.exit(2, f"Export failed: {exc}\n")


if __name__ == "__main__":
    main()
