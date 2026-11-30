# Atlas Ferry · Tiled tileset examples

When an artist swaps two cells in a sprite sheet, Tiled still uses the original local tile IDs. A collision shape can move onto a lamp, and an animation can play the wrong frames. This free example lets you inspect the three files side by side.

## Run the example

Download [two_tile_example.py](two_tile_example.py) and run it with Python 3 in a directory where you can create files. It uses the Python standard library.

```sh
python two_tile_example.py
```

The script creates a new directory named `atlas-ferry-two-tile`. Open the following external tilesets in Tiled, leaving both PNGs beside them.

| File | What to inspect |
| --- | --- |
| `old.tsj` | The wall is tile 0 and has a collision rectangle. Tile 1 owns an animation whose frames are 1 and 0. |
| `new.tsj` | The artist swapped the wall and lamp in `new.png`. The destination starts with no annotations. |
| `expected.tsj` | The wall at tile 1 has the rectangle. The lamp at tile 0 plays frame 0 for 220 ms, then frame 1 for 140 ms. |

Atlas Ferry is an offline browser utility for transferring metadata between compatible external Tiled tilesets. The full utility is available on [itch.io](https://reachshujath.itch.io/atlas-ferry). This repository contains a free worked example. If you face this problem in your own game, the [issue tracker](https://github.com/reachshujath/atlas-ferry-sample/issues) is open for a short description of the file format and what you had to rebuild. Please use a synthetic example if you include files.

You may use and adapt the fixture generator and its outputs for personal and commercial game development, testing and teaching. AI assisted with the code and documentation. This project is independent of Tiled.

## Free tileset for game projects

[Canal Works](canal-works/) includes an original 32-pixel canal terrain set, eight quayside props and an editable Tiled map. [Download the complete kit](https://raw.githubusercontent.com/reachshujath/atlas-ferry-sample/main/canal-works/Canal-Works-1.0.zip).

## Check two-way warp links

[Warp Pair Check 1.0](warp_pair_check.py) finds missing destinations and return links in a Tiled JSON map. Save the script and run `python warp_pair_check.py level.tmj`. Each `Warp` object needs a `target` property of type `object` pointing to its partner. Run with `--help` for custom names and supported inputs. Free for personal and commercial game development.

## Scrolling background for side-scrollers

[Meridian Observatory](meridian-observatory/) includes four original pixel-art layers, an editable Tiled map and an offline camera preview.

## Share a map with its artwork

[Map Handoff](map-handoff/) checks the files a Tiled map references and bundles them into a portable ZIP. The free offline utility includes a worked example using Canal Works.
