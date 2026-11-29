#!/usr/bin/env python3
"""Warp Pair Check 1.0 | Read-only preflight for two-way warps on a Tiled JSON map.

Save this file and run: python warp_pair_check.py level.tmj
Set each warp object's Tiled class to Warp. Add an object-reference property
named target and select the partner. Pass --warp-class or --property to use
your game's names. Supports explicit map objects inside nested group layers.
Use on flattened exports if classes or properties are inherited from templates.
One-way travel and cross-map destinations use different game rules.

Exit 0 for valid pairs, 1 for routing findings, 2 for unreadable or unsupported
input. Works offline with Python 3.8+ and its standard library.
You may use and adapt this tool for personal and commercial game development.
AI assisted with implementation and documentation.
"""
import argparse
import json
import sys
from pathlib import Path


def objects(layers):
    for layer in layers:
        if layer["type"] == "group":
            yield from objects(layer["layers"])
        elif layer["type"] == "objectgroup":
            for obj in layer["objects"]:
                yield obj


def inspect_map(data, warp_class, prop_name):
    if data.get("type") != "map":
        raise ValueError("expected a Tiled JSON map")
    index = {}
    warps = {}
    for obj in objects(data["layers"]):
        if "template" in obj:
            raise ValueError("flatten template objects before checking this map")
        key = obj["id"]
        if type(key) is not int or key < 1 or key in index:
            raise ValueError(f"invalid or duplicate object ID {key!r}")
        index[key] = obj
        if (obj.get("class") or obj.get("type")) == warp_class:
            warps[key] = obj
    if not warps:
        return [], [f"No objects with class {warp_class!r} found."]
    routes = {}
    findings = []
    for key, obj in warps.items():
        props = [p for p in obj.get("properties", []) if p["name"] == prop_name]
        label = f"{obj.get('name') or warp_class} (ID {key})"
        if len(props) != 1 or props[0].get("type") != "object":
            findings.append(f"{label}: expected one object property {prop_name!r}")
            continue
        target = props[0].get("value")
        if type(target) is not int or target not in warps or target == key:
            findings.append(f"{label}: {target!r} must point to a different {warp_class}")
            continue
        routes[key] = target
    pairs = []
    for key, target in routes.items():
        if routes.get(target) != key:
            findings.append(f"ID {key} -> {target}: missing return link to {key}")
        elif key < target:
            pairs.append((key, target))
    return sorted(pairs), findings


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("map", type=Path)
    parser.add_argument("--warp-class", default="Warp")
    parser.add_argument("--property", default="target")
    args = parser.parse_args()
    try:
        data = json.loads(args.map.read_text(encoding="utf-8-sig"))
        pairs, findings = inspect_map(data, args.warp_class, args.property)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError) as error:
        print(f"Cannot check map: {error}", file=sys.stderr)
        return 2
    for first, second in pairs:
        print(f"Pair: {first} <-> {second}")
    for message in findings:
        print(message)
    print(f"{len(pairs)} valid pair(s), {len(findings)} finding(s)")
    return int(bool(findings))


if __name__ == "__main__":
    sys.exit(main())
