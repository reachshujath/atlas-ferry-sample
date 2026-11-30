"""Map Handoff 1.0 | Build a portable ZIP from a Tiled map and its artwork."""

import argparse
import json
import os
import re
import tempfile
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET


FORMATS = {
    "map": {".tmj", ".tmx", ".json"},
    "tileset": {".tsj", ".tsx", ".json"},
    "template": {".tx", ".tj", ".json"},
    "image": {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp"},
}


def check_property(kind, value):
    if kind == "class" or (kind == "file" and value):
        raise ValueError("custom class or file property needs manual review; no ZIP created")


def json_refs(node):
    if not isinstance(node, dict):
        raise ValueError("expected a Tiled object")
    for prop in node.get("properties", []):
        check_property(prop.get("type"), prop.get("value"))
    for field, kind in (("source", "tileset"), ("image", "image"), ("template", "template")):
        if field in node:
            yield kind, node[field]
    for key in ("layers", "objects", "tilesets", "tiles", "wangsets", "wangcolors",
                "colors", "terrains"):
        for child in node.get(key, []):
            yield from json_refs(child)
    for key in ("object", "tileset", "objectgroup"):
        if key in node:
            yield from json_refs(node[key])


def references(data, kind, suffix):
    xml_template = suffix == ".tx" and not data.lstrip(b"\xef\xbb\xbf \t\r\n").startswith(b"{")
    if suffix in {".tmx", ".tsx"} or xml_template:
        root = ET.fromstring(data)
        if root.tag != kind:
            raise ValueError(f"expected a Tiled {kind}, found {root.tag!r}")
        for node in root.iter():
            if node.tag == "property":
                check_property(node.get("type"), node.get("value") or node.text)
            for tag, field, target in (("tileset", "source", "tileset"),
                                       ("image", "source", "image"),
                                       ("object", "template", "template")):
                if node.tag == tag and field in node.attrib:
                    yield target, node.attrib[field]
    else:
        root = json.loads(data)
        if not isinstance(root, dict) or root.get("type") != kind:
            raise ValueError(f"expected a Tiled JSON {kind}")
        yield from json_refs(root)


def referenced_path(root, parent, name):
    if not isinstance(name, str) or not name or name.startswith("/") or "\\" in name:
        raise ValueError(f"expected a portable relative file path, found {name!r}")
    path = parent
    for part in name.split("/"):
        if part in (".", ""):
            continue
        if part == "..":
            if path == root:
                raise ValueError(f"reference leaves project root: {name!r}")
            path = path.parent
            continue
        if (part.startswith(".") or part.endswith((" ", ".")) or
                re.search(r'[<>:"|?*\x00-\x1f]', part) or
                re.fullmatch(r"(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\..*)?", part, re.I)):
            raise ValueError(f"nonportable or hidden path: {name!r}")
        # Exact spelling matters when the recipient uses a case-sensitive disk.
        if not any(entry.name == part for entry in path.iterdir()):
            raise ValueError(f"missing file or path spelling mismatch: {name!r}")
        path = path / part
        if path.resolve() != path or path.is_symlink():
            raise ValueError(f"linked paths need manual review: {name!r}")
    if not path.is_file():
        raise ValueError(f"expected a regular file: {name!r}")
    return path


def collect(root, entry):
    pending = [(entry, "map")]
    files = {}
    folded = {}
    while pending:
        path, kind = pending.pop()
        name = path.relative_to(root).as_posix()
        if path.suffix.lower() not in FORMATS[kind]:
            raise ValueError(f"{name}: unsupported {kind} extension")
        if name in files:
            if files[name][0] != kind:
                raise ValueError(f"{name}: conflicting reference types")
            continue
        for prefix in [name, *(p.as_posix() for p in Path(name).parents)]:
            if folded.setdefault(prefix.casefold(), prefix) != prefix:
                raise ValueError(f"filename case collision: {prefix}")
        data = path.read_bytes()
        files[name] = (kind, data)
        if kind != "image":
            try:
                for target, value in references(data, kind, path.suffix.lower()):
                    pending.append((referenced_path(root, path.parent, value), target))
            except (ValueError, OSError, ET.ParseError, AttributeError, TypeError) as exc:
                raise ValueError(f"{name}: {exc}") from exc
    return files


def write_zip(output, files):
    if output.suffix.lower() != ".zip":
        raise ValueError("use a .zip output filename")
    with tempfile.TemporaryDirectory(dir=output.parent) as work:
        tmp = Path(work) / "handoff.zip"
        with zipfile.ZipFile(tmp, "w") as archive:
            for name, (_, data) in sorted(files.items()):
                info = zipfile.ZipInfo(name)
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, data)
        # Publish the complete archive without replacing a previous handoff.
        if os.name == "nt":
            os.rename(tmp, output)
        else:
            os.link(tmp, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("map", help="map path, relative to the project root")
    parser.add_argument("--root", type=Path, default=Path.cwd(),
                        help="common folder containing the map and all referenced artwork")
    parser.add_argument("--zip", type=Path, metavar="OUTPUT",
                        help="write a new ZIP; omit to preview its contents")
    args = parser.parse_args()
    try:
        root = args.root.resolve(strict=True)
        entry = referenced_path(root, root, args.map.replace(os.sep, "/"))
        files = collect(root, entry)
        for name, (kind, data) in sorted(files.items()):
            print(f"{kind:9} {len(data):9,} bytes  {name}")
        print(f"{len(files)} files. Open {entry.relative_to(root).as_posix()} after extraction.")
        if args.zip:
            write_zip(args.zip, files)
            print(f"Created {args.zip}")
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(1, f"Map Handoff: {exc}\n")


if __name__ == "__main__":
    main()
