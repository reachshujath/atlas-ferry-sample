# Tile Tempo

Convert looping animations from a Tiled JSON tileset into whole ticks for a fixed-step game. See which frames would vanish, how far ordinary rounding would shift each loop and how many loops to play before repeating the schedule.

**[Get tile_tempo.py](tile_tempo.py)** using GitHub’s **Download raw file** button. Run the following commands in the folder containing the script. Use Python 3.9 or later with no extra packages. On Windows you can use `py -3` in place of `python`.

```sh
python tile_tempo.py --demo
python tile_tempo.py "terrain.tsj" --hz 60
python tile_tempo.py "terrain.tsj" --hz 60 --json
```

Replace `terrain.tsj` with an external JSON tileset. Use your simulation tick rate, which may differ from the monitor refresh rate. The script reads the file locally and prints a report. It never edits your artwork or tileset.

## Why repeat five loops?

The [two-tile example](../two_tile_example.py) has a lamp animation with frames lasting 220 and 140 milliseconds. The built-in demo uses those timings. At 60 ticks per second the frames need 13.2 and 8.4 ticks. Rounding each independently gives 21 ticks, or 350 ms, for a 360 ms loop. After a hundred loops that animation finishes a second early.

| Loop | Hold tile 1 for | Hold tile 0 for | Elapsed ticks |
| ---: | ---: | ---: | ---: |
| 1 | 13 ticks | 9 ticks | 22 |
| 2 | 13 ticks | 8 ticks | 43 |
| 3 | 13 ticks | 9 ticks | 65 |
| 4 | 13 ticks | 8 ticks | 86 |
| 5 | 14 ticks | 8 ticks | 108 |

Play every row in sequence, then return to row 1. The full schedule takes exactly 1.8 seconds. Repeating only the first row loses that alignment.

## Use the result

- Each animation is keyed by its owner’s local tile ID. Read the columns in `tile_ids` order, including repeated IDs. Each number in `holds` is a duration in ticks.
- A **zero** means that occurrence has no visible tick. The report identifies the affected frame positions starting at 1. Inspect the corresponding rows in JSON. Consider a higher simulation rate or longer durations. Forcing each zero to one changes the total time. Check event triggers separately.
- **Drift** is the signed difference between independently rounded holds and the original loop. Negative means early. **Largest timing error** measures the proposed schedule at frame boundaries.
- Each boundary is rounded from elapsed time to the nearest tick, with halves rounded up. The individual boundary error is at most half a tick. The schedule ends when the loop boundary first falls on an exact tick. Each animation has its own repeat length.

Inputs are UTF-8 TSJ files of up to 8 MiB, with positive integer millisecond durations and nonnegative local IDs up to 2,147,483,647. Rates are whole numbers from 1 to 1,000 Hz. The total schedule is limited to 100,000 frame holds across all animations. An empty animation list on a tile is invalid. A tileset without animations gives an empty report. Input errors exit with status 2.

This timing check assumes continuous looping from time zero. It does not check image files, tile existence, rendering, engine playback or event delivery. The separate [Atlas Ferry example](../README.md) covers metadata transfer when artwork moves.

[Official Tiled JSON format](https://doc.mapeditor.org/en/stable/reference/json-map-format/) · [FrameSprite on integer timing](https://www.framesprite.com/guides/sprite-animation-integer-tick-error-budget)

Independent, AI-assisted utility. Free to use in personal and commercial projects.
