# Loop Shift

**Find one loop for all the layers of a game soundtrack.** Try nearby cut points without changing the loop length or moving one instrument out of sync with another. See which channels get worse and optionally hear both cuts in a comparison WAV.

[Get loop_shift.py](loop_shift.py) · [Other audio tools](../README.md)

Open the script link and select **Download raw file**. Run it locally with Python 3.9 or newer. It needs no third-party packages. It reads your WAVs without editing or uploading them.

## Hear the tradeoff

Run this in the script folder. Use `py -3` on Windows or `python3` on macOS and Linux if needed.

```sh
python loop_shift.py --demo --preview compare.wav
```

Play the new file at a comfortable volume. The first three seconds repeat the original loop three times. After half a second of silence, the next three seconds repeat the suggested loop three times. Listen at the joins within each section. The transition into or out of silence is not a loop join.

The demo uses two synthetic tones. Both selections last exactly 48,000 frames. The suggested cut moves both boundaries forward by one frame.

| Layer | Original error | Suggested error | What changed |
| --- | ---: | ---: | --- |
| 1 | 20,000 | 1 | The cut avoids a spike at the very start. |
| 2 | 0 | 600 | **Worse.** The new last frame includes a smaller spike. |

Shifting only layer 1 would change its timing relative to layer 2. Try both layers together, then solo each before deciding. A smaller score does not guarantee a better sound.

## Check your own stems

1. Export aligned tracks from the same origin through the same endpoint. Leave extra audio before and after the intended loop if you want to search in both directions.
2. Choose a start frame (included) and stop frame (excluded), counting from zero. One stereo frame contains both channels. At 48 kHz the example below selects seconds 1 through 3, a two-second loop, and searches up to 96 frames (2 ms) either way.
3. Review the proposed start and stop. Try the same pair on **every** stem. If your editor uses an inclusive end, enter one less than the reported stop.

```sh
python loop_shift.py --start 48000 --stop 144000 --radius 96 drums.wav "bass layer.wav" --preview audition.wav
python loop_shift.py --start 48000 --stop 144000 drums.wav "bass layer.wav" --radius 96 --json
```

Stems are numbered in file order. Channel 1 is mono or left, channel 2 is right. **WORSE** marks any increase. JSON lists these as stem and channel pairs in `worse`. **No alternative** means only the original fits the search, as happens with a full-file selection. **Unchanged** means other positions were tried but none scored lower.

## What the score measures

At the wrap, subtract the last sample from the first. Compare that step with the step immediately before it and the one immediately after. The larger absolute difference is the channel error, in raw PCM units. The lowest worst-channel error wins. Ties prefer the smallest move, then the earlier start. Louder tracks can dominate. The search does not evaluate beat, phrase, phase alignment, codec or engine behavior. Check the result in your game.

* Use 1–8 standard RIFF PCM16 mono or stereo WAVs with identical sample rate (8,000–192,000 Hz) and frame count. Limit 64 MiB combined and 4–6,000,000 frames per file. Export standard PCM if using float, compressed or extensible WAV.
* Select at least four frames. Radius defaults to 128 frames, allowed range 0–8,192. Embedded loop markers are ignored.
* Optional preview accepts up to ten seconds per loop. Use a fresh .wav filename. It averages the stems equally per channel and duplicates mono into stereo when needed. No fades, gain matching or loop metadata. The preview is for listening only.
* Exit 0 means a report ran. Exit 2 indicates an input or output error.

[Godot synchronized audio](https://docs.godotengine.org/en/stable/classes/class_audiostreamsynchronized.html) · [Audacity on stereo crossings](https://manual.audacityteam.org/man/select_menu_at_zero_crossings.html)

Version 1.0 · Free, independent, AI-assisted code and guide. Tested with synthetic audio.
