# Crop Check

**Which painted cells fall outside your planned level?** Try a fixed rectangle against an infinite Tiled map before you export a level or resize a copy. Get a count by layer, example coordinates to inspect, and the smallest expansion of your rectangle that keeps every painted tile cell.

[crop_check.py](crop_check.py) · [More game tools](../README.md)

Free offline script for Python 3.9+. No packages or tileset images required. Reads one JSON map and leaves it unchanged.

## Try a two-by-two level

Open the script link and select **Download raw file**. In a terminal in the saved folder, run the command below. Replace `python` with `py -3` on Windows or `python3` as needed.

```sh
python crop_check.py --demo
```

The proposed area starts at (0, 0) and covers columns 0–1 and rows 0–1. Four of six placements fall outside it.

| Layer | Outside cells (x, y) | Action |
| --- | --- | --- |
| 1 | (−1, 0) and (2, 0) | Inspect one cell left and right. |
| 3, hidden in a group | (0, −1) and (0, 2) | Inspect one cell above and below. |
| 4, objects | Excluded | Check objects separately in Tiled. |

Expanding by one tile on each edge gives **−1 −1 4 4** in x, y, width, height order. If an outlier is accidental, inspect it in the original map before committing to a larger level.

## Check a map

1. Save a copy of an infinite orthogonal map in Tiled JSON format (.tmj). Choose CSV for the tile layer format so the JSON contains numeric arrays. Keep layer and group offsets at zero.
2. Enter the top-left tile column and row, then the positive width and height in tiles. For example, the commands below check columns −8 through 23 and rows −4 through 13.

```sh
python crop_check.py "my level.tmj" -8 -4 32 18
python crop_check.py "my level.tmj" -8 -4 32 18 --json
```

3. Review the layer IDs and up to eight outside coordinates per tile layer. **Grow** lists extra cells in left, top, right, bottom order. **Suggested** gives a new rectangle. Run again with those four values to check it. No cropping or origin changes are performed.

A painted cell is a nonzero tile ID, including flipped tiles. Stacked cells count once per layer. Hidden layers count too. The suggested area never shrinks your choice. It ignores empty cells, so it can differ from [Tiled’s automatic conversion](https://doc.mapeditor.org/en/latest/manual/using-infinite-maps/), which uses layer bounds. Large empty stretches between distant chunks do not need to be allocated as a grid.

**Limits.** This checks stored cell coordinates only. It skips object and image layers, including tile objects. Inspect those layers, sprite overhang, parallax, tileset references and game camera limits separately. A zero outside count alone cannot establish a safe export. This tool requires unique positive layer IDs and nonoverlapping [numeric chunks](https://doc.mapeditor.org/en/latest/reference/json-map-format/#chunk) within each tile layer. No Base64, compression or offsets. Use UTF-8, up to 8 MiB, 1,000 layers, 32 levels, 20,000 chunks and 500,000 stored cells including blanks. Inputs use signed 32-bit coordinates and dimensions. Very distant cells may imply an impractical rectangle. Exit 0 means a report ran, including reports with outside cells. Exit 2 means input error.

Version 1.0 · AI-assisted code and guide. Tested with example data. Independent of Tiled.
