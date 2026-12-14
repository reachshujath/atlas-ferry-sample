# Stem Delta

**Which tracks changed in the new bounce?** Compare two complete folders of WAV exports before sending revisions to a mix engineer. Stem Delta lists names that appeared or disappeared and shows where the first and last audio differences occur in each comparable pair.

Free, offline, no packages. Use Python 3.10 or newer. Save [stem_delta.py](stem_delta.py) with **Download raw file**. Open a terminal in that folder. On Windows replace `python3` with `py`.

## Try it first

```sh
python3 stem_delta.py --demo
```

The demo uses temporary WAVs and removes them on exit. Drums stays the same, Guide disappears and Harmony appears. In Vocal the changed frames run from 2000 through 3999. At 8000 Hz that means **start listening at 0.25 seconds and stop at 0.50 seconds**. Only the interval boundaries are known. There may be unchanged samples between them.

## Check your exports

1. Put the **previous full export** and **new full export** in separate folders. Finish exporting before you start. Use identical names for corresponding tracks and a common timeline origin.
2. Run the command with the old folder first. Surround paths containing spaces with quotes.

```sh
python3 stem_delta.py "Song v1" "Song v2"
```

3. Compare the report with the edits you intended. Check the flagged section in your audio editor. Tell the engineer which files replace earlier tracks, which are additions and whether any parts should be removed. The script never sends or modifies a track.

| Result | What to check |
| --- | --- |
| Same PCM | Audio sample bytes and layout match. Check markers and broadcast timestamps separately. |
| Changed PCM | Review the indicated span from the start of the file. Dither or a small gain change can affect the entire song. |
| Layout changed | Compare rate, channels, bit depth and length. Sample comparison was skipped. |
| New or missing name | Check for renames, omissions or a partial export. Unpaired files receive no audio inspection. |
| Unreadable | A paired file could not be compared. Check its format and whether the render completed. |

## Limits and automation

- Only ordinary top-level `.wav` files are considered. Pairing uses exact names. Conflicting case or Unicode spellings stop the comparison. Avoid live folders. A before-and-after inventory catches many concurrent changes but cannot guarantee a consistent snapshot.
- Supports mono or stereo RIFF/WAVE integer PCM at 8, 16, 24 and 32 bits. Extensible PCM requires full-width samples and an unspecified or standard mono/stereo mask. Float, compressed, segmented and RF64 files are outside scope. Exporting again can itself introduce differences.
- This is a byte comparison of PCM data. It cannot verify alignment, audible similarity, metadata, mix quality or the integrity of every WAV chunk. No offset correction, trimming or loudness normalization is applied.
- Add `--json` for structured output. Frame numbers are zero-based and inclusive. Displayed seconds are rounded to six decimals with an exclusive end. Layout arrays contain Hz, channels, bits and frames in that order. Exit 0 means the report completed, 1 means it includes unreadable pairs, and 2 indicates an input or folder error.

[MixPass handoff guidance](https://mixpass.co/guides/prepare-a-song-for-mixing) · [WAVE format reference](https://www.mmsp.ece.mcgill.ca/Documents/AudioFormats/WAVE/WAVE.html) · [Other audio tools](../README.md)

Version 1.0 · AI-assisted development · Tested with generated WAV files from Python and FFmpeg.
