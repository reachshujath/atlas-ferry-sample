"""Before Delete 1.0 | Read-only Tiled JSON link preview. Python 3.9+. AI-assisted."""
import argparse
from collections import defaultdict, deque
import json
import math
from pathlib import Path
import sys

MAX_BYTES = 8 * 1024 * 1024
MAX_DEPTH = 32
MAX_ENTRIES = 100_000
MAX_PATH = 1024


def _unique(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError(f"Duplicate JSON key: {key!r}")
        data[key] = value
    return data


def _number(raw):
    number = float(raw)
    if not math.isfinite(number):
        raise ValueError("Non-finite JSON number")
    return number


def _list(owner, field, required=False):
    values = owner.get(field, None if required else [])
    if not isinstance(values, list) or not all(isinstance(v, dict) for v in values):
        raise ValueError(f"Expected an array of records in {field}")
    return values


def _name(record, default=""):
    name = record.get("name", default)
    if not isinstance(name, str) or len(name) > 256:
        raise ValueError("Expected a name of at most 256 characters")
    return name


def parse(text):
    """Index explicit object links. The objects dict uses integer map IDs."""
    if not isinstance(text, str) or len(text) > MAX_BYTES or len(text.encode("utf8")) > MAX_BYTES:
        raise ValueError("Expected at most 8 MiB of UTF-8 JSON text")
    try:
        doc = json.loads(text.removeprefix("\ufeff"), object_pairs_hook=_unique,
                         parse_constant=_number, parse_float=_number)
    except RecursionError as exc:
        raise ValueError("JSON nesting too deep") from exc
    if not isinstance(doc, dict) or doc.get("type") != "map":
        raise ValueError("Expected a Tiled JSON map with type 'map'")
    objects, links, warnings = {}, [], []
    count = 0

    def step(n=1):
        nonlocal count
        count += n
        if count > MAX_ENTRIES:
            raise ValueError("More than 100,000 layers, objects and properties combined")

    def inspect(owner, path, source=None):
        if len(path) > MAX_PATH:
            raise ValueError("Layer or object path longer than 1,024 characters")
        if owner.get("class") or (source is not None and owner.get("type")):
            warnings.append(f"{path}: inherited class properties were not inspected")
        if "template" in owner:
            warnings.append(f"{path}: unresolved template, check a detached export copy")
        if source is not None and "gid" in owner:
            warnings.append(f"{path}: inherited tile properties were not inspected")
        props = _list(owner, "properties")
        step(len(props))
        seen = set()
        for prop in props:
            name = _name(prop)
            if not name or name in seen:
                raise ValueError(f"{path}: unnamed or duplicate property {name!r}")
            seen.add(name)
            kind = prop.get("type", "string")
            target = prop.get("value")
            if kind == "object":
                if type(target) is not int or target < 0:
                    raise ValueError(f"{path}: {name!r} must contain a nonnegative object ID")
                if target:
                    links.append(dict(source=source, path=path, property=name, target=target))
            elif kind == "class" or isinstance(target, (dict, list)):
                warnings.append(f"{path}: {name} has untyped class or nested members, skipped")
            elif kind not in ("string", "int", "float", "bool", "color", "file"):
                warnings.append(f"{path}: {name} has an unsupported property type, skipped")

    def visit(parent, path, depth):
        if depth > MAX_DEPTH:
            raise ValueError("More than 32 nested groups")
        for i, layer in enumerate(_list(parent, "layers", True)):
            step()
            here = f"{path} / [{i}] {_name(layer) or '(unnamed layer)'}"
            kind = layer.get("type")
            if kind not in ("group", "objectgroup", "tilelayer", "imagelayer"):
                raise ValueError(f"{here}: unsupported layer type")
            if ("objects" in layer and kind != "objectgroup") or ("layers" in layer and kind != "group"):
                raise ValueError(f"{here}: layer contents conflict with layer type")
            inspect(layer, here)
            if kind == "group":
                visit(layer, here, depth + 1)
            elif kind == "objectgroup":
                for obj in _list(layer, "objects", True):
                    step()
                    oid = obj.get("id")
                    if type(oid) is not int or oid <= 0 or oid in objects:
                        raise ValueError(f"{here}: invalid or duplicate object ID {oid!r}")
                    location = f"{here} / #{oid} {_name(obj) or '(unnamed object)'}"
                    objects[oid] = location
                    inspect(obj, location, oid)

    inspect(doc, "Map")
    visit(doc, "Map", 0)
    return dict(objects=objects, links=links, warnings=warnings)


def read_map(path):
    """Load a single local map without resolving templates, tilesets or project files."""
    with Path(path).open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Input exceeds 8 MiB")
    return parse(data.decode("utf8"))


def _indirect(index, removed):
    """One shortest trail per indirect object, with its next hop toward a removed ID."""
    inbound = defaultdict(list)
    for edge in index["links"]:
        if edge["source"] is not None and edge["source"] not in removed:
            inbound[edge["target"]].append(edge)
    # Multiple roots keep direct losses out of the review list even in cycles.
    queue = deque((oid, 0) for oid in sorted(removed))
    seen = set(removed)
    while queue:
        target, distance = queue.popleft()
        for edge in inbound.get(target, ()):
            source = edge["source"]
            if source in seen:
                continue
            seen.add(source)
            queue.append((source, distance + 1))
            if distance:
                yield dict(edge, distance=distance + 1)


def preview(index, ids):
    """Separate direct losses, previously missing targets and indirect review candidates."""
    removed = set()
    for oid in ids:
        if type(oid) is not int or oid not in index["objects"]:
            raise ValueError(f"Unknown object ID {oid!r}")
        removed.add(oid)
    if not removed:
        raise ValueError("Specify at least one object ID")
    broken, existing = [], []
    for link in index["links"]:
        if link["source"] in removed:
            continue
        if link["target"] in removed:
            broken.append(link)
        elif link["target"] not in index["objects"]:
            existing.append(link)
    return dict(removed=sorted(removed), broken=broken, existing=existing,
                indirect=list(_indirect(index, removed)), warnings=index["warnings"],
                scope="Explicit object properties in this map only")


def _display(s):
    return json.dumps(s, ensure_ascii=True)[1:-1]


def main(argv=None):
    cli = argparse.ArgumentParser(description="Preview references affected by removing Tiled map objects. No file changes.")
    cli.add_argument("map", help="path to a Tiled JSON map (.tmj)")
    cli.add_argument("ids", type=int, nargs="+", help="object IDs to preview together")
    cli.add_argument("--json", action="store_true", help="machine-readable report")
    args = cli.parse_args(argv)
    try:
        report = preview(read_map(args.map), args.ids)
    except (OSError, ValueError) as exc:
        print("Cannot inspect map:", _display(str(exc)), file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("Proposed removal:", ", ".join(f"#{n}" for n in report["removed"]))
        print(report["scope"] + ". No file was changed.")
        for key, label in [("broken", "Would lose a target"), ("existing", "Already missing")]:
            print(f"\n{label} ({len(report[key])})")
            for item in report[key]:
                print(f"  {_display(item['path'])} | {_display(item['property'])} -> #{item['target']}")
        print(f"\nIndirect objects to review ({len(report['indirect'])})")
        for item in report["indirect"]:
            print(f"  {_display(item['path'])} | {_display(item['property'])} -> "
                  f"#{item['target']} ({item['distance']} steps from removal)")
        if report["warnings"]:
            print("\nReview manually")
            for warning in report["warnings"]:
                print("  " + _display(warning))
    return 1 if report["broken"] else 0


if __name__ == "__main__":
    sys.exit(main())
