# Anchor Shift

Does a door placed in Tiled jump when your engine draws it from the center? Convert an orthogonal tile object’s position to another anchor while keeping the same four world-space corners. Handles rotation, negative coordinates and fractional positions.

**Free · Python 3.10+ · Offline · No extra packages**

## Test a door at two angles

Save [anchor_shift.py](anchor_shift.py) and [objects.csv](objects.csv) together with GitHub’s **Download raw file** button. Open a terminal there. Substitute `py -3` for `python` on Windows if necessary.

```shell
python anchor_shift.py objects.csv
python anchor_shift.py objects.csv --target topleft --json
```

The first command gives center coordinates. The second requests the rotated top-left point instead.

| Original bottom-left | Size | Clockwise angle | Change to center | New center |
| --- | --- | ---: | --- | --- |
| 100, 80 | 32 × 48 | 0° | +16, −24 | 116, 56 |
| 100, 80 | 32 × 48 | 90° | +24, +16 | 124, 96 |

At 90°, the local right direction points down and the local up direction points right. The center moves right 24 and down 16. If your engine already converts the origin, applying this adjustment again will move the sprite twice.

## Use your positions

Prepare a comma-separated UTF-8 file with this exact header. Each row represents one object, using its displayed width and height before rotation. Use pixels, positive X right, positive Y down and clockwise degrees. Include any parent or layer translation in the supplied position if you want world coordinates.

```csv
object,x,y,width,height,degrees,anchor
door,100,80,32,48,90,bottomleft
```

- **object** is a unique, case-sensitive code of 1–48 ASCII letters, digits, periods, underscores or hyphens.
- **anchor** is the source origin. Use topleft, top, topright, left, center, right, bottomleft, bottom or bottomright. For an orthogonal Tiled tile object, unspecified resolves to bottomleft. Check the tileset alignment first.
- **--target** accepts the same nine explicit anchors and defaults to center. Set that origin in your renderer and use the new position with the same size and rotation. Convert angle units or sign separately if needed.
- Use positive sizes and plain decimal values of magnitude up to 100,000,000 with up to eight fractional digits, no leading zeros or exponent notation. Maximum 1,000 records and 128 KiB.

## Verify the result

The script rotates the local vector from old to new anchor, then adds it to the old position. **Corners** follow the original tile’s top-left, top-right, bottom-right and bottom-left in that order after rotation. **Bounds** enclose them along the world axes. The rotated top-left corner may differ from the upper-left of those bounds.

To check a conversion, put the new position and anchor into a copy of your CSV and target the original anchor. Compare the corners allowing for floating-point rounding. Text rounds coordinates to eight decimal places. JSON retains the calculated values. Exit 0 means success and 2 means an input error.

This independent AI-assisted tool reads only the prepared CSV. It does not parse maps, adjust for trimmed art, tile offsets, flips, perspective or isometric projection, or configure a game engine. Use matching local rectangles without extra transforms.

Save [test.py](test.py) beside both files and run `python -B test.py` for checks across all nine anchors.

[Developer question](https://discourse.mapeditor.org/t/door-object-position-is-different-in-phaser-than-in-tiled/7487) · [Tiled object alignment](https://doc.mapeditor.org/en/stable/manual/editing-tilesets/) · [Rotation reference](https://doc.mapeditor.org/en/stable/reference/tmx-map-format/) · [More Tiled tools](../README.md)
