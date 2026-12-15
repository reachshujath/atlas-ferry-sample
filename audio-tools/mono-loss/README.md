# Mono Loss 1.0

**Find the moments that go quiet on a mono speaker.** Scan a stereo WAV offline, then jump to flagged passages using timestamps or Audacity labels. Useful for reviewing a podcast, voice recording or game mix before delivery.

[Get mono_loss.py](mono_loss.py) · [More audio tools](../README.md)

## Try the 2.5-second example

Open the script link and select **Download raw file**. Open a terminal in the saved folder. Use Python 3.9 or later with its standard library. On Windows, you can replace `python` with `py -3`.

```sh
python mono_loss.py --demo
```

The demo generates a tone in memory without playing sound. Each section lasts half a second.

| Seconds | Signal | What to expect |
| --- | --- | --- |
| 0–0.5 | Identical sides | No loss |
| 0.5–1 | Equal and opposite | Full cancellation |
| 1–1.5 | Right side inverted at 75% amplitude | About 16.99 dB loss |
| 1.5–2 | Left only | About 3.01 dB loss, below the default threshold |
| 2–2.5 | Both silent | Counted separately |

## Review your recording

```sh
python mono_loss.py "episode.wav" --labels review.txt
python mono_loss.py "episode.wav" --window-ms 100 --threshold 6 --floor -60
python mono_loss.py "episode.wav" --json
```

1. Start with the first command. Choose a new text filename. If no region qualifies, no file is created. Existing files are never replaced.
2. Open the same WAV at time zero in Audacity. Use **File → Import → Labels** for the new text file. Labels use tab-separated start seconds, end seconds and a description.
3. Compare the marked passages in stereo and on a separate mono copy using **Tracks → Mix → Mix Stereo Down to Mono**. Keep the original. Check dialogue and important sounds by ear before changing anything.

The second command uses shorter windows and flags smaller drops. The third prints JSON with zero-based start frames and exclusive end frames. Full cancellation has a null worst dB value. No audio is uploaded or modified.

## Read the results

The tool averages left and right samples and compares the result's RMS level to the square root of the mean of the two channel powers. Positive dB values indicate loss. A region's reported value is the worst window inside it. Adjacent windows of the same flagged type are joined. Timestamps use minutes and seconds from the start of the WAV.

- **Window** defaults to 250 ms. Choose 50–2000 whole milliseconds. Windows do not overlap and include a short final block.
- **Floor** defaults to −55 dBFS. Choose −96 to 0. Silent blocks and blocks below the input floor are counted separately and skipped.
- **Threshold** defaults to 9 dB. Choose 3.1–100. These settings are listening aids. Brief events, specific frequencies and a voice masked by music can escape detection. A flag may also reflect an intentional stereo effect.

Use one standard little-endian RIFF/WAVE stereo 16-bit PCM file from 8 to 192 kHz, up to 30 minutes, 90 million frames and 400 MB, whichever comes first. Export a compatible copy for float, compressed, extensible or RF64 files. Exit 0 means the scan completed. Exit 2 indicates an input or output error.

[Editor report](https://forum.audacityteam.org/t/export-problems-voice-lines-disappeared-without-headphones/53300) · [Audacity mixing](https://manual.audacityteam.org/man/tracks_menu_mix.html) · [Label format](https://manual.audacityteam.org/man/importing_and_exporting_labels.html)

Free for personal and commercial projects. AI-assisted development. Tested with synthetic WAV files.
