"""Route Waypoints 1.0 | Export Tiled polylines as map-space waypoints.

python route_waypoints.py map.tmj
python route_waypoints.py --demo

Prints JSON for orthogonal maps. Each route lists its vertices in drawing
order, map pixel coordinates, grid cells, and distance in pixels from the
start. Includes hidden layers. Coordinates use Tiled's right/down axes.
Parallax is a camera effect and is excluded. Detach object templates in a
copy first. Python 3.8+ standard library. Free for personal and commercial
use. AI-assisted development.
"""
import argparse
import json
import math
from pathlib import Path


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("Expected a finite numeric coordinate or dimension.")
    return value


def rotation(degrees):
    angle = number(degrees) % 360
    axes = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}
    if angle in axes:
        return axes[angle]
    radians = math.radians(angle)
    return math.cos(radians), math.sin(radians)


def routes(doc):
    if doc.get("type") != "map" or doc.get("orientation") != "orthogonal":
        raise ValueError("Use an orthogonal Tiled JSON map.")
    w, h = number(doc["tilewidth"]), number(doc["tileheight"])
    if min(w, h) <= 0:
        raise ValueError("Tile dimensions must be positive.")
    result = []

    def visit(layers, parent_x, parent_y, parent_path):
        for layer in layers:
            kind = layer["type"]
            if kind not in ("group", "objectgroup"):
                continue
            dx = parent_x + number(layer.get("offsetx", 0)) + w * number(layer.get("x", 0))
            dy = parent_y + number(layer.get("offsety", 0)) + h * number(layer.get("y", 0))
            path = parent_path + [layer.get("name", "")]
            if kind == "group":
                visit(layer["layers"], dx, dy, path)
                continue
            for obj in layer["objects"]:
                if "template" in obj:
                    raise ValueError("Detach object templates on a copy before export.")
                if "polyline" not in obj:
                    continue
                points = obj["polyline"]
                if not isinstance(points, list) or len(points) < 2:
                    raise ValueError("A route requires at least two vertices.")
                cx, cy = dx + number(obj["x"]), dy + number(obj["y"])
                cos, sin = rotation(obj.get("rotation", 0))
                length = 0.0
                vertices = []
                previous = None
                for point in points:
                    u, v = number(point["x"]), number(point["y"])
                    x, y = cx + cos*u - sin*v, cy + sin*u + cos*v
                    if previous is not None:
                        length += math.hypot(u - previous[0], v - previous[1])
                    vertices.append(dict(x=x, y=y, column=math.floor(x/w),
                                         row=math.floor(y/h), distance_px=length))
                    previous = u, v
                result.append(dict(id=obj["id"], name=obj.get("name", ""),
                                   layer=path, length_px=length, vertices=vertices))
    visit(doc["layers"], 0, 0, [])
    return dict(routes=result)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("map", nargs="?", type=Path)
    source.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    try:
        if args.demo:
            route = dict(id=7, name="Ferry", x=24, y=8, rotation=90,
                         polyline=[dict(x=0, y=0), dict(x=16, y=0), dict(x=16, y=32)])
            group = dict(type="objectgroup", name="Routes", offsetx=8, objects=[route])
            doc = dict(type="map", orientation="orthogonal", tilewidth=16, tileheight=16, layers=[group])
        else:
            doc = json.loads(args.map.read_text(encoding="utf-8-sig"))
        print(json.dumps(routes(doc), indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, AttributeError, KeyError, OverflowError, RecursionError) as exc:
        parser.exit(2, f"Could not export routes: {exc}\n")


if __name__ == "__main__":
    main()
