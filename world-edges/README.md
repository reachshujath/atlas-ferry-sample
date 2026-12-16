# World Edges

A pier meets a market at its northern end and a canal farther south. Which rows belong to each neighbour? World Edges reads explicit rectangles in a Tiled world file and lists the pixel ranges to inspect on both maps. It also reports overlapping rectangles separately.

Free, offline and AI-assisted. This Python tool never opens referenced maps, loads images or edits your project.

## Try a seam check

Save [world_edges.py](world_edges.py) and [harbor.world](harbor.world) in the same folder using GitHub’s **Download raw file** button. The example is a geometry fixture with fictional map names. No TMX files are needed. Use Python 3.10 or later with no additional packages. On Windows, try `py` in place of `python`.

```sh
python world_edges.py harbor.world --focus pier.tmx
python world_edges.py harbor.world
python world_edges.py harbor.world --json
```

The east edge of the pier is 160 pixels long. Read the local ranges from top to bottom. A range such as [0,64) includes pixels 0 through 63.

| Pier east edge | Matching west edge | Review |
| --- | --- | --- |
| [0,64) | Market [32,96) | Compare the two strips at different local offsets. |
| [64,80) | Canal [0,16) and market [96,112) | Both meet this stretch. Check which should appear. |
| [80,128) | Canal [16,64) | Check the transition to the canal. |
| [128,160) | None | Check whether this is an intentional outer edge. |

The full report also shows a 64 × 16 pixel overlap between the canal and market. The tower only touches the pier at a corner, which has no edge length.

## Check your own world

1. Use an explicit `.world` JSON file with a maps array. Each entry needs a unique printable fileName plus integer x, y, width and height in **pixels**. Negative origins are fine. If sizes are omitted, enter verified pixel sizes in a copy. Pattern-based worlds are unsupported.
2. Run the full report first. Look for positive-area overlaps, which can be intentional. Then pass `--focus "maps/pier.tmx"` using the exact fileName to see one map’s edges and only the overlaps involving that map. A neighbouring pair can overlap each other even when neither overlaps the focused map.
3. North and south use horizontal offsets increasing to the right. East and west use vertical offsets increasing downward. World ranges share one coordinate system. Local ranges start at each map’s own top or left edge. For 16-pixel tiles, a local range [32,96) covers tile indices 2 through 5.
4. Check the actual artwork and gameplay in your editor. This is a rectangle comparison. It cannot inspect painted tiles, infer intended gaps or run terrain and Automapping rules.

**Open** means no exact opposing edge touches that interval. An overlapping rectangle can still cover it. **Shared** means one exact neighbour. **Multiple** means at least two. Counts refer to spans on individual sides, so a common seam can appear from both directions. Overlap pairs are listed once. No individual pixel grid is allocated.

For automation use `--json` to get the world size in maps, focus, span counts, directed edges with peer offsets, and overlap rectangles. Exit 0 means a completed review, including findings. Invalid or unsupported inputs exit 2.

## Limits and tests

UTF-8 JSON up to 1,000,000 bytes, 1–200 maps, exact case-sensitive names up to 240 printable characters. Position magnitudes and positive sizes may reach 1,000,000,000 pixels. Duplicate keys are rejected. If a report would include over 30,000 neighbour references, use a focused review. Reports can contain local filenames, so check before sharing.

For self-tests, save [test.py](test.py) beside both files and run `python -B test.py`.

[Tiled world format](https://doc.mapeditor.org/en/stable/manual/worlds/) · [Designer question about adjacent maps](https://discourse.mapeditor.org/t/automapping-not-working-between-neighboring-maps-inside-a-world/7335) · [More Tiled tools and the Atlas Ferry example](../README.md)
