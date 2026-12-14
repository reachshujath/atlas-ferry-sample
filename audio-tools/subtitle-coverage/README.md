# Subtitle Coverage

Find the exact stretches where only one of two SRT tracks shows subtitles. A translator can split one long caption into two adjoining cues without triggering a gap. Use the report as a seek list when reviewing an original and a translation of **the same cut**.

[subtitle_coverage.py](subtitle_coverage.py) · [More tools for editors](../README.md)

Free offline script for Python 3.9 or newer. No packages, network connection or media file needed. The report omits caption text and file paths. It leaves both files untouched.

## Try a 7-second scene

Open the script link and select **Download raw file**. In a terminal in that folder, run the command below. Use `py -3` on Windows or `python3` on macOS or Linux if needed.

```sh
python subtitle_coverage.py --demo --min-ms 250
```

| Time in seconds | First track | Second track | What to review |
| --- | --- | --- | --- |
| 1.000–4.000 | One cue | Two cues meeting at 2.500 | Fully covered |
| 5.000–5.800 | Visible | Silent on screen | Seek to 5.000 and check the start of the next line |
| 5.800–7.000 | Visible | Visible | Both active |
| 7.000–7.090 | Off | Visible | A 90 ms tail, hidden by the filter |

Both tracks are active together for 4,200 ms. The report retains totals for both differences but lists just one seek window.

```text
00:00:05,000 --> 00:00:05,800 | FIRST ONLY | 800 ms
```

## Review your files

```sh
python subtitle_coverage.py "original.srt" "translation.srt"
python subtitle_coverage.py "original.srt" "translation.srt" --min-ms 250
python subtitle_coverage.py "original.srt" "translation.srt" --json
```

- **FIRST ONLY** means a cue is active in the original while the translation has none. **SECOND ONLY** means the reverse. Review both directions. Look for intentional reading pauses, accessibility cues, offsets or different media edits before changing a translation.
- The script sorts each track and merges overlapping or adjoining intervals. Numbering, line breaks and wording do not affect matching. Each interval includes its start and excludes its end.
- The default shows differences of at least 1 ms. Set a minimum in whole milliseconds (0–999999999). The filter applies to each continuous difference separately. It never changes the totals. Remove it for a final check.
- JSON gives each side’s active and exclusive milliseconds, total window count, hidden count and visible start/end pairs in milliseconds. Exit 0 indicates a completed report even if differences exist. Exit 2 indicates an input problem.

**Limits.** Use UTF-8 SubRip files up to 8 MiB and 50,000 cues each. Each block needs a numeric identifier of 1–9 digits, a timing line like the example with spaces around the arrow, and one or more text lines. Separate blocks with blank lines. Use two-digit hours, comma milliseconds, positive durations and no extra positioning fields or arrow tokens in dialogue. Convert other encodings on a copy. A cue containing only formatting can count as active. Matching time coverage cannot establish that the words are correct, complete or synchronized with speech.

[Translator’s comparison problem](https://github.com/SubtitleEdit/subtitleedit/issues/8792) · [SubRip structure](https://loc.gov/preservation/digital/formats/fdd/fdd000569.shtml)

Version 1.0 · AI-assisted code and guide. Tested with synthetic tracks.
