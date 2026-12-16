# Phase Match

A new bend joins a moving conveyor belt. Which frame should it start on, and how far through that frame? Phase Match compares two repeating sequences and finds every whole-millisecond offset that keeps their labelled states aligned. If none works, check when the two loops first disagree from a common start.

This free, AI-assisted Python tool runs offline. It reads timing tables only. It does not inspect artwork, connect to a game engine or modify project files.

## Try a working join

Save [phase_match.py](phase_match.py), [straight.csv](straight.csv), [bend.csv](bend.csv) and [drift.csv](drift.csv) in the same folder using GitHub’s **Download raw file** control. Open a terminal there. Use Python 3.10 or later with no extra packages. On Windows, try `py` in place of `python`.

```sh
python phase_match.py straight.csv bend.csv --elapsed 475
```

Both loops take 300 ms. The bend starts with the middle phase. Advance it by 200 ms relative to the reference clock. When the straight belt has been running for 475 ms, seek the bend to **75 ms** because (475 + 200) modulo 300 is 75.

| Loop | Local time | Frame index | Phase | Time into frame |
| --- | ---: | ---: | --- | ---: |
| Straight | 175 ms | 1 | middle | 75 ms |
| Bend | 75 ms | 0 | middle | 75 ms |

Frame indices start at zero. Both advance to exit in another 75 ms. Starting the bend at the beginning of its middle frame would make that change late.

## Try an impossible join

```sh
python phase_match.py straight.csv drift.csv
```

The total durations still match. At 240 ms the second loop enters exit while the straight belt remains in middle until 250 ms. No fixed shift can compensate for the different phase lengths. This comparison assumes both loops start at zero. It does not measure drift inside your engine.

## Use your own data

Prepare two UTF-8 CSVs, one row per displayed frame, in playback order.

```csv
phase,duration_ms
entry,100
middle,150
exit,50
```

1. Give both sides the same phase label when their visible edges should meet. Labels are case-sensitive. Adjacent frames with the same label can have different durations. The comparison combines their time, including across the loop boundary.
2. Pass the existing loop first and the new one second. Set `--elapsed` to the time since the reference started, in whole milliseconds. It defaults to 0. Use the same clock and playback speed for both.
3. Read the suggested seek position in the added loop. For repeated motifs several advances can work. The tool chooses the smallest resulting seek position. If both loops stay in one matching phase, any offset works.
4. Check the join in your game. An engine that rounds seek times, restarts clips or advances animations independently can still produce seams.

Add `--json` for the timing details. Status **aligned** means zero advance works, **shift** requires an advance and **incompatible** means no constant advance works. A null seek means no solution. Frame time remaining refers to that individual frame. Label equality only tests the states you describe.

Use 1–256 frames per file, 1–1,000,000 ms per frame and up to 32,768 bytes per file. Labels use 1–48 ASCII letters, digits, dots, underscores or hyphens. Use positive decimal durations without leading zeros and elapsed time from 0 through 10¹⁵. A completed comparison exits 0, including an incompatible pair. Input errors exit 2.

For self-tests, save [test.py](test.py) beside the example files and run `python -B test.py`.

[Developer’s conveyor problem](https://discussions.unity.com/t/syncing-different-animated-tiles/1672548) · [Tile Tempo for fixed-step playback](../tile-tempo/README.md) · [Tiled examples and Atlas Ferry](../README.md)
