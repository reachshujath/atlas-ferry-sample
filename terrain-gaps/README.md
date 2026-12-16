# Terrain Gaps

Find missing edge or corner markings in a Tiled tileset. Get a printable diagram for every combination of two terrain indexes, along with local tile IDs, possible rotations and the nearest existing pattern to edit.

**Free · Offline · Python 3.10+ · Standard library only**

## Find two missing connections

Save [terrain_gaps.py](terrain_gaps.py) and [practice.tsj](practice.tsj) together using GitHub’s **Download raw file**. Open a terminal there. On Windows, use `py -3` in place of `python` if needed.

```shell
python terrain_gaps.py practice.tsj --set 0 --pair 1 2 --sheet review.html
```

Open **review.html** in a browser. Missing patterns appear first. The practice sheet has 16 cells, with two annotations deliberately left out. Color 1 is grass and 2 is road. Read edges clockwise from north.

| N E S W | Desired road | One candidate | Another option |
| --- | --- | --- | --- |
| 1 1 2 2 | South and west bend | Turn tile 6 clockwise 90° | Copy tile 1 and mark south as 2 |
| 2 1 2 1 | Vertical straight | Turn tile 5 clockwise 90° | Copy tile 2 and mark north as 2 |

You should see **14/16** direct patterns. The checker only reads JSON. To open the example in Tiled too, save [make_sheet.py](make_sheet.py) and run `python make_sheet.py` in the same folder to create **practice.png**. In a copy of the example, mark local tiles 3 and 10 with the two missing patterns and rerun the check using a fresh output filename. Expect 16/16.

## Check your art

1. Save an external Tiled JSON tileset (.tsj) using square cells on one image sheet. Choose an edge or corner terrain set. Supply its zero-based position in **wangsets** with `--set`.
2. Choose two distinct color indexes with `--pair`. The first color is 1. For transitions to unmarked space, try `--pair 0 1`. Zero means unset. This checklist omits the all-unset background and checks 15 patterns.
3. For corner sets read **NE, SE, SW, NW**. For edge sets read **N, E, S, W**. Numbers in the diagram identify indexes. Diagram colors are arbitrary.
4. Review suggestions against artwork and enabled transformations before editing. The nearest pattern differs in the fewest marks without rotation. Use a new copy when editing to preserve existing coverage. The checker never writes to the source.

```shell
python terrain_gaps.py practice.tsj --set 0 --pair 0 1
python terrain_gaps.py practice.tsj --set 0 --pair 1 2 --json
```

The text and JSON reports include up to five example IDs per pattern and one source per possible rotation angle. The HTML shows the first rotation candidate. JSON lists excluded tile IDs with blank marks or values outside the selected pair. An intentional subset, permitted transforms or a different brush setup can make missing direct markings harmless.

## Limits and checks

Modern eight-index **wangid** arrays only. No mixed sets, image collections, artwork inspection or brush simulation. Maximum 4 MiB UTF-8 and 50,000 entries in the selected set. Use a new .html path with `--sheet` or use `--json` separately. A completed report exits 0 even with gaps. Input errors exit 2.

Save [test.py](test.py) and both scripts beside the example and run `python -B test.py`. The tests cover rotations, closest edits and invalid files. AI assisted with this independent tool and original example. You may use the example artwork in personal and commercial game projects.

[Designer question](https://discourse.mapeditor.org/t/problem-with-terrain-tool/4667) · [Tiled terrain guide](https://doc.mapeditor.org/en/stable/manual/terrain/) · [Index order](https://doc.mapeditor.org/en/stable/reference/tmx-map-format/) · [More tools](../README.md)
