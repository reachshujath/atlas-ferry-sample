# Label Fit

**Will the translated label stay inside its button?** Give each line a pixel budget and check a batch against the actual advances, glyph offsets and kerning in a text-format BMFont. Get a list of records to inspect in the game, without printing their wording.

[label_fit.py](label_fit.py) · [More game tools](../README.md)

Free offline Python 3.9+ script. No extra packages, textures, game project or network needed.

## Try a ten-pixel button

Open the script link, choose **Download raw file** and run this in the folder containing the script. Substitute `py -3` on Windows or `python3` where needed.

```sh
python label_fit.py --demo
```

In the example font, A and V each advance the cursor by 6 pixels. Kerning removes 2 pixels between them. That puts the cursor exactly at 10, yet A starts a pixel to the left and V reaches 2 pixels beyond the right edge.

| Record | Example | Budget | Result |
| --- | --- | ---: | --- |
| 2 | AV | 10 | Review both edges. Allow 1 px on the left and 2 on the right. |
| 3 | V | 8 | Within model. The cursor stops at 6 and the rectangle reaches 8. |
| 4 | V plus a trailing space | 8 | Review the 9 px advance. The space adds no bitmap width. |
| 5 | OK | 9 | Unknown. Both glyphs are missing. |

## Check your own labels

1. Export a **Unicode BMFont text** descriptor with pair kerning. Use its native pixel scale. XML, JSON and binary files are unsupported.
2. Make a UTF-8 CSV with the exact header below. For each button use the available width after removing icons and padding. Keep the label’s spaces. Quote fields containing commas or double quotes.
3. Run the script, then inspect flagged records with the actual font and settings in your engine. Record 1 is the header.

```csv
pixels,text
10,AV
8,V
8,"V "
9,OK
```

```sh
python label_fit.py "menu.fnt" "labels.csv"
python label_fit.py "menu.fnt" "labels.csv" --json
```

**Read the results.** Left and right spill measure how far the glyph rectangles extend beyond the label area. Transparent padding may be included. Advance excess measures the final cursor overrun separately. Check the origin, padding, strings and available space before shortening a translation. Unknown means the script withheld a width verdict. Missing characters appear as Unicode codes.

**Scope.** Use plain, left-aligned, single-line text with pair kerning on and no wrapping, extra spacing, fallback, shaping or scaling. Resolve placeholders first. The script accepts printable ASCII, simple Latin, Greek and Cyrillic characters and selected punctuation and currency signs. It flags combining marks, possible markup using angle, square or curly brackets, and unsupported text as unknown. It cannot detect every markup convention or assess vertical fit. Always test real screens.

**Input limits.** UTF-8 font up to 16 MiB, 8,192 characters per line, 65,536 glyphs with Unicode scalar IDs, nonnegative advances and up to 100,000 kerning pairs. Use standard integer fields and counts. Negative fallback IDs are unsupported. CSV up to 2 MiB, 10,000 labels, 1–512 characters per label, width 1–999999 without leading zeros. No tabs, NUL or embedded newlines. Text output shows the first 100 records with full totals. JSON includes all records. Exit 0 means the report completed. Exit 2 indicates invalid input.

[BMFont metrics](https://www.angelcode.com/products/bmfont/doc/file_format.html) · [Game UI overflow and localization](https://backstage8.com/en/insights/game-ui-text-overflow-and-pseudolocalization)

Version 1.0 · AI-assisted development and documentation. Tested with synthetic data.
