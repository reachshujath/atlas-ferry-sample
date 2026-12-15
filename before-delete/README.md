# Before Delete

**Which links in your Tiled map would break if you removed several objects together?** Get a repair list for the objects that stay, separate from old problems and things worth playtesting. Preview any combination without changing the map.

[Download the Python script](https://raw.githubusercontent.com/reachshujath/atlas-ferry-sample/main/before-delete/before_delete.py) · [Example map](station.tmj) · [More game tools](../README.md)

Free, offline, Python 3.9 or later. No packages, images or project files required.

## Try the two gates

Save [before_delete.py](before_delete.py) and [station.tmj](station.tmj) in the same folder using **Download raw file**. Open a terminal there. On Windows you can use `py -3` in place of `python`.

```sh
python before_delete.py station.tmj 7
python before_delete.py station.tmj 7 8
```

The station's two gates point at each other. Removing just the east gate (#7) leaves three broken links. Removing both gates leaves only two because the west gate's destination goes away with it.

| Result when removing #7 and #8 | What to do |
| --- | --- |
| Map property `start` and switch #9's `opens` both point to #7 | Choose a new starting point. Reassign or clear the switch target. |
| Switch #9's `fallback` already points to missing #99 | Investigate separately. The proposed removal did not cause this. |
| Bell #10 still points to switch #9 | Playtest the bell. Its direct link remains intact, but the switch's behaviour may change. |

## Check your own map

1. Save a Tiled JSON map (.tmj). In Tiled, use the numeric object IDs of the objects you plan to remove. Layer and tile IDs have different meanings.
2. Supply all proposed IDs together. For example, to test objects #12 and #43 and save a machine-readable report, run the following command.

```sh
python before_delete.py "my level.tmj" 12 43 --json > report.json
```

3. Repair each incoming link in a working copy. The report gives the source path and property name. Layer positions in square brackets start at zero. Run the same preview again before removing anything.

The JSON fields are `removed`, `broken`, `existing`, `indirect`, `warnings` and `scope`. A null source means a map or layer property. Each indirect object appears once with the next hop along one shortest chain to a removed object. Distance counts links. Direct losses take precedence even if a longer path also exists.

| Exit code | Meaning |
| --- | --- |
| 0 | No new direct losses found within scope. Review any warnings. |
| 1 | One or more surviving owners would lose a target. The report is valid. |
| 2 | Invalid input or arguments, including an unknown object ID. |

## Limits

- Scans explicit object properties on the map, layers, nested groups and map objects, including hidden layers. A zero target is unset. Plain integers, text, scripts and tile collision objects are outside this check.
- The reader does not open external templates, tilesets or project classes. Review warnings about inherited data or nested properties. For template instances, try a separate export with templates detached.
- Accepts UTF-8 JSON maps up to 8 MiB, 32 group levels and 100,000 combined layers, objects and properties. Names are limited to 256 characters and generated paths to 1,024. Duplicate IDs, keys or property names are rejected. The check covers references, without validating the entire map or simulating game behaviour.

## Verification

With the three test scripts and station map in this folder, run `python -m unittest -v`. Tests use synthetic maps and compare indirect distances with an independent forward search. Try a copy of your own level before relying on the results.

[Tiled JSON format](https://doc.mapeditor.org/en/stable/reference/json-map-format/#property) · [Object references](https://doc.mapeditor.org/en/stable/reference/tmx-map-format/#property) · [Template export](https://doc.mapeditor.org/en/stable/manual/using-templates/#detaching-template-instances)

Version 1.0 · AI-assisted code and guide. Independent of Tiled.
