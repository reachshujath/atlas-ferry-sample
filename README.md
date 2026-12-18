# Atlas Ferry · Tiled tileset examples

When an artist swaps two cells in a sprite sheet, Tiled still uses the original local tile IDs. A collision shape can move onto a lamp, and an animation can play the wrong frames. This free example lets you inspect the three files side by side.

## Try the free Harbor walkthrough without Python

1. On [Atlas Ferry on itch.io](https://reachshujath.itch.io/atlas-ferry), find **Download demo**. Extract `Atlas-Ferry-Harbor-Demo.zip` and open `index.html` in a desktop browser.
2. Choose **Barrier collision**. The artist repainted the barrier, so matching pixels alone can’t tell you where its collision rectangle belongs.
3. To check the result in Tiled, open `harbor-expected.tsj` beside the extracted PNGs. The rectangle moved from tile 2 to tile 7. Tile 6 kept its decoration property.

The walkthrough uses fixed examples. **For your own files**, Atlas Ferry ($7 minimum) runs offline in desktop Chrome or Edge. It transfers tile metadata between two external `.tsj` tilesets, each using one PNG with the same tile dimensions. You choose matches for repainted tiles. If you need to change tile IDs already placed in a `.tmj` map, this tool leaves those IDs untouched.

## Run the example

The separate two-tile example below uses Python.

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

**Verification.** The Atlas Ferry 1.0.0 transfer code reproduced both expected tilesets, including the two animation timings above. The Harbor test used a manual match from 2 to 7 for the repainted barrier.

If you face this problem in your own game, the [issue tracker](https://github.com/reachshujath/atlas-ferry-sample/issues) is open for a short description of the file format and what you had to rebuild. Please use a synthetic example if you include files.

You may use and adapt the fixture generator and its outputs for personal and commercial game development, testing and teaching. AI assisted with the code and documentation. This project is independent of Tiled.

## Free tileset for game projects

[Canal Works](canal-works/) includes an original 32-pixel canal terrain set, eight quayside props and an editable Tiled map. [Download the complete kit](https://raw.githubusercontent.com/reachshujath/atlas-ferry-sample/main/canal-works/Canal-Works-1.0.zip).

## Check two-way warp links

[Warp Pair Check 1.0](warp_pair_check.py) finds missing destinations and return links in a Tiled JSON map. Save the script and run `python warp_pair_check.py level.tmj`. Each `Warp` object needs a `target` property of type `object` pointing to its partner. Run with `--help` for custom names and supported inputs. Free for personal and commercial game development.

## Scrolling background for side-scrollers

[Meridian Observatory](meridian-observatory/) includes four original pixel-art layers, an editable Tiled map and an offline camera preview.

## Share a map with its artwork

[Map Handoff](map-handoff/) checks the files a Tiled map references and bundles them into a portable ZIP. The free offline utility includes a worked example using Canal Works.

## Paint an animated GIF as a tile

[Download GIF Tile Press 1.0](https://raw.githubusercontent.com/reachshujath/atlas-ferry-sample/main/gif_tile_press.py). This free offline converter makes a PNG sheet and a Tiled tileset. Each complete GIF frame becomes a tile cell. Paint tile 0 to play the loop. Use artwork you own or have permission to convert.

With Python 3.9+ and Pillow installed, run:

```sh
python gif_tile_press.py --demo beacon.zip
python gif_tile_press.py lamp.gif lamp.zip
```

The first command creates an original three-frame beacon you can use in a game. The second converts your own GIF. Extract the ZIP, keep both files together and open tile.tsj in Tiled. Positive frame delays are preserved. A missing or zero delay becomes 100 ms, and the tile loops indefinitely. For setup and size limits, run the script with --help after installing Pillow.

## Check a padded tile sheet before importing it

[Download Atlas Border Inspector 1.0](https://raw.githubusercontent.com/reachshujath/atlas-ferry-sample/main/atlas_border_inspector.py). For a PNG with duplicated edge pixels, the inspector checks the actual padding and reports the tile size, margin and spacing to enter in Tiled. If an edge or corner differs, it identifies the first affected tile and pixel. Your source stays untouched.

Install Python 3.9 or newer and Pillow (`python -m pip install Pillow`). Try the built-in clean and damaged samples, then check your sheet using its playable tile dimensions:

```sh
python atlas_border_inspector.py --demo
python atlas_border_inspector.py terrain.png 16 16
python atlas_border_inspector.py terrain.png 16 16 --border 2
```

A two-pixel border on each side gives margin 2 and spacing 4. The automatic check tries borders 1–8 and reports ambiguity if multiple grids fit. Use an explicit border for widths up to 16. Supports rectangular, fully filled grids of static PNG cells with symmetric padding and no extra gutters. A passing sheet can still show seams caused by engine sampling or camera settings.

## Count tile use in a map

[Tile Tally 1.0](tile_tally.py) counts every explicitly placed tile in a Tiled JSON map and sorts the report from least to most used. Each entry shows the tileset, local tile ID, tile-layer count and tile-object count. Rotated and flipped instances count toward the same tile.

Download the script with GitHub’s **Download raw file** button. With Python 3.8+ installed, try `python tile_tally.py --demo`. For a worked example, extract [Canal Works](canal-works/) beside the script and run the command below from the directory containing both the script and the extracted map.

```sh
python tile_tally.py sample-quay.tmj
```

The Canal Works example contains 107 placements across 18 distinct tiles. Use array-based tile data (CSV layer format) and detach object templates on a copy before export. The report includes hidden layers and infinite-map chunks. Tiles that never appear and animation-only frames are outside its scope. No additional packages required.

## Export a route as waypoints

[Route Waypoints 1.0](route_waypoints.py) converts each polyline on an orthogonal Tiled JSON map into an ordered list of map pixels, grid cells and cumulative pixel distances. Use the output for patrol routes, moving platforms or camera paths. Object rotation and group and layer offsets are applied before grid conversion. Coordinates increase rightward and downward.

Download the script using **Download raw file**. With Python 3.8+ installed, try the built-in route or supply your own map:

```sh
python route_waypoints.py --demo
python route_waypoints.py level.tmj
```

The demo turns a three-point path through 90 degrees. Its exported pixels are (32, 8), (32, 24) and (0, 24), at distances 0, 16 and 48 pixels. The tool prints JSON and leaves the map untouched. Hidden layers are included. Use standalone polyline objects, detaching templates on a copy before export. Coordinates describe the authored map, before any camera parallax or game-engine transforms.

## Review map notes during a playtest

[Map Note Checklist 1.0](map_note_checklist.html) reads a Tiled JSON map and turns its nonempty text objects into a printable checklist. Download the HTML file with GitHub’s **Download raw file** button, then open the saved file in a desktop browser. Choose **Try sample map** for a two-task harbor playtest, or open your own .tmj or .json file (up to 8 MiB).

Select a layer to show its notes. Each note has an object ID, layer path and layer-local pixel coordinates so you can find it in the editor. Tick items as you test, then choose **Save checklist (.txt)** or **Print** for the visible selection. Checkmarks survive layer changes during the session. Save your results before loading another map or closing the page.

Hidden layers are included. Template instances are counted and skipped. Detach them on a copy to include inherited text. The tool runs offline without dependencies and leaves the map untouched. Free for personal and commercial use. AI-assisted development.

## Export tile IDs and sprite rectangles

[Atlas Region Index 1.0](atlas_region_index.py) turns a single-image Tiled JSON tileset into a CSV lookup table for a game renderer. Each row gives the zero-based local tile ID, top-left pixel x and y, width and height. Margin, spacing and partial final rows are supported. Download the script using **Download raw file** and run it with Python 3.8 or newer. It uses the standard library and works offline.

```sh
python atlas_region_index.py --demo
python atlas_region_index.py canal-works.tsj > regions.csv
python atlas_region_index.py canal-works.tsj --pixel 40 12
```

Use a fresh output filename for the CSV. The last command finds the rectangle containing a pixel measured from the top-left of the sheet. On the Canal Works tileset it returns local ID 1 at (32, 0), size 32 × 32. A pixel in padding or an empty cell returns exit code 1. The tool reads the dimensions declared in a standalone TSJ. Image collections, packed irregular sprites and map-global IDs are outside its scope. Free for personal and commercial use. AI-assisted development.

## Use a Tiled layer in a C game

[Grid to C 1.0](grid_to_c.py) exports a tile layer to a C99 header. Download the raw Python file and run these commands with Python 3.8+ in a terminal. Choose a fresh filename when redirecting output.

```sh
python grid_to_c.py --demo --layer 1
python grid_to_c.py level.tmj --list
python grid_to_c.py level.tmj --layer 1 --name quay > quay.h
```

Replace 1 with the layer ID printed by `--list`. Include `"quay.h"` in your C source and read `grid_quay[row][column]`. A value of −1 marks an empty cell. Other values are zero-based local sprite indices. The demo produces two rows, `{0, 1, -1}` and `{-1, 2, 0}`.

Use one tileset, a finite map and uncompressed JSON array layer data. Flipped or rotated tiles are rejected. Coordinates are relative to the selected layer. The converter reads map data only and does not validate the artwork. No packages or Tiled plugins required. Free for personal and commercial use. AI-assisted development.

## Place event IDs on a map image

[Cell Overlay 1.0](cell_overlay.html) is a free offline worksheet for level designers. Download the raw HTML file and open it in a desktop browser. Choose a PNG of your orthogonal map and enter the tile width and height in pixels. The grid must divide the image exactly. You can also experiment on the blank grid.

Click a cell or enter its zero-based column and row. Enter a dialogue or event ID of up to 12 digits and choose **Save cell**. To erase, save a blank value. Map and tile dimensions lock while entries exist. **Export CSV** saves one row per map row with empty cells intact. IDs such as 007 retain their digits in the CSV file. Import columns as text in a spreadsheet to preserve leading zeros.

Export before closing or reloading. Use a fresh session for each map or event layer. The tool works with a PNG of up to 16 megapixels and grids of up to 65,536 cells. Free for personal and commercial projects. AI-assisted development.

## Keep animation loops in time

[Tile Tempo](tile-tempo/README.md) reads an external JSON tileset and plans whole-tick frame durations for a fixed-step game. Try the lamp in the two-tile example at 60 Hz. The report shows which frames would be skipped and how to repeat a sequence of loops without accumulating timing error. Free, offline and AI-assisted.

## Check translated button labels

[Label Fit](label-fit/README.md) compares single-line labels with pixel budgets using a Unicode BMFont text descriptor. Check kerning, left and right overhang and cursor advances before testing in your game. Free, offline and AI-assisted.

## Check an infinite map before cropping

[Crop Check](crop-check/README.md) finds painted tile cells outside a proposed rectangle in a Tiled JSON map. Inspect example coordinates and see how far each edge must move to keep the tiles. Object and image layers need separate review. Free, offline and AI-assisted.

## Reconcile animation frames across computers

[Frame Reunion](frame-reunion/README.md) compares small inventories before you transfer rendered images. Find matching copies, conflicting versions and gaps across machines. It keeps unresolved frames out of the rerender list. Free, offline and AI-assisted.

## Preview broken links before removing map objects

[Before Delete](before-delete/README.md) checks a group of Tiled object IDs together. Find properties that would lose a target, separate old problems and see which other objects to playtest. Free, offline and AI-assisted.

## Join a moving tile animation

[Phase Match](phase-match/README.md) compares the phase labels and frame durations of two loops. Find the exact frame and time to start a newly placed tile, or see why a fixed shift cannot keep the pair aligned. Free, offline and AI-assisted.

## Check where neighbouring maps meet

[World Edges](world-edges/README.md) lists matching pixel ranges on both sides of a Tiled world boundary. Inspect open stretches, multiple neighbours and overlapping rectangles. Free, offline and AI-assisted.

## Decode a flipped tile value

[GID Lens](gid-lens/README.md) turns a signed or unsigned map value into tile flags and a candidate local ID. Check source corners, find an equivalent square rotation and mirror, or rebuild a test value. Free, offline and AI-assisted.

## Find missing terrain transitions

[Terrain Gaps](terrain-gaps/README.md) compares direct edge or corner patterns in a Tiled JSON tileset. Print diagrams and check possible rotations or edits on a copy. Free, offline and AI-assisted.

## Convert a tile object’s origin

[Anchor Shift](anchor-shift/README.md) converts between nine anchor positions while preserving rotated corners. Compare the new coordinates and bounds with your renderer. Free, offline and AI-assisted.
