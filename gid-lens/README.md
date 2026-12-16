# GID Lens

Why did a tile with local ID 71 turn into 1610612908? Tiled stores transformation flags in the same 32 bits as the global tile ID (GID). GID Lens separates them, shows where each corner goes and gives a rotation and optional mirror for renderers without a diagonal flip.

Free, offline and AI-assisted. This Python utility works with individual values from a map or debugger. It never reads or edits project files.

## Inspect a value

Save [gid_lens.py](gid_lens.py) with GitHub’s **Download raw file** button. Open a terminal in that folder. Use Python 3.10 or later with no additional packages. On Windows you can use `py` in place of `python`.

```sh
python gid_lens.py --inspect 1610612908 --starts 1,101,500
```

For this example, the map has three tilesets whose first global IDs are 1, 101 and 500. Replace that list with the **firstgid** values from your own map in increasing order. Use all of them, starting with 1. They can differ across maps.

| Step | Result |
| --- | --- |
| Represent the value in hex | 0x600000AC |
| Read the top four bits | 0110 means vertical and diagonal on an orthogonal map |
| Clear all four flags | Global ID 172 |
| Find the greatest start no higher than 172 | 101, the second tileset at zero-based index 1 |
| Subtract the start | Local ID 71 |

On a square tile the source top-left moves to bottom-left. The equivalent is 270° clockwise, or 90° counterclockwise. Use either the original flags **or** the equivalent transform. Applying both would transform the tile twice.

## Reproduce the value and compare a signed log

```sh
python gid_lens.py --compose 1 71 6 --starts 1,101,500
python gid_lens.py --inspect -2147483476 --starts 1,101,500
python gid_lens.py --inspect 0x800000AC --starts 1,101,500 --json
python gid_lens.py --inspect 0x300000AC --starts 1,101,500 --orientation hexagonal
```

The first command rebuilds the original example from **tileset index, local ID, flag value**. The next two commands describe the same horizontally flipped tile. A signed debugger can show a negative number when the highest bit is set. In the final example the hexagonal rotation bits add up to 180°.

## Choose the flag value

Add the values for the desired flags. The default orientation is orthogonal. Pass `--orientation isometric` or `--orientation hexagonal` as appropriate.

| Value | Orthogonal and isometric | Hexagonal |
| ---: | --- | --- |
| 8 | Horizontal flip | Horizontal flip |
| 4 | Vertical flip | Vertical flip |
| 2 | Swap x and y first | Rotate 60° clockwise |
| 1 | Unused bit 29, cleared for lookup | Rotate 120° clockwise |

For square equivalents, use screen coordinates with y increasing downwards. Rotate about the centre first, then mirror left to right if requested. Corner labels use T for top, B for bottom, L for left and R for right. The output maps source to destination. It does not calculate sprite placement, pivots or rectangular tile bounds. Hexagonal output reports individual flags without a square corner mapping.

## Limits

- A candidate ID can fall in a gap or beyond the last real tile. Verify it against the tileset, especially for image collections. A cleared GID of zero has no tile, even if stray flags are present.
- Use a signed or unsigned 32-bit decimal value or up to eight unsigned hexadecimal digits prefixed by 0x. Enter 1–256 strictly increasing starts in the range 1–268435455 without spaces. Compose accepts flag values 0–15 and rejects local IDs that cross the next start.
- Add `--json` for structured output. Exit 0 means the calculation completed. Input errors exit 2. For tests save [test.py](test.py) beside the script and run `python -B test.py`.

[Tiled GID reference](https://doc.mapeditor.org/en/latest/reference/global-tile-ids/) · [Developer question](https://discourse.mapeditor.org/t/need-help-understanding-exported-flipped-tiles/5383) · [More Tiled tools and the separate Atlas Ferry example](../README.md)
