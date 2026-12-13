# Chapter Drift 1.0

After cutting a podcast intro, does the interview still start where your show notes say it does? Compare the labels from your final Audacity edit with a separately written chapter list. This offline check reports discrepancies without touching either file.

## Try a two-minute check

1. Save the raw versions of [chapter_drift.py](chapter_drift.py), [markers.txt](markers.txt) and [notes.txt](notes.txt) in one folder. On GitHub, open each file and choose **Download raw file**.
2. Open a terminal in that folder. Use Python 3.9 or newer. No extra packages are needed.

```sh
python chapter_drift.py markers.txt notes.txt
```

On Windows you can replace `python` with `py -3`. On macOS or Linux try `python3`.

3. Expect three findings. Interview starts at 120.8 seconds. Dropping the fraction gives 00:02:00, so the note at 00:02:05 is **five clock seconds late**. Credits appears only in the labels. Archive appears only in the notes. Listen at the marker before changing the note. Check whether a missing chapter was cut or renamed.

If your team rounds to the nearest second, run this instead. Half seconds round up. Interview now shows +4s.

```sh
python chapter_drift.py markers.txt notes.txt --nearest
```

## Check a real episode

- Export a single chapter label track in [Audacity’s standard text format](https://manual.audacityteam.org/man/importing_and_exporting_labels.html). Use three tab-separated fields per row, with nonnegative start and end seconds (decimal point) and a unique title. For a region only the start is compared. Spectral continuation lines and unnamed labels are unsupported.
- Copy only the chapter lines from the episode description into a second UTF-8 text file. Write one timestamp and title per line, such as `00:14:03 Studio visit`. Use at least two hour digits. Omit bullets, links and introductory prose. Save both files as UTF-8.
- Substitute your filenames in the command above. Put quotes around paths containing spaces. A plus sign means the notes point later than the chosen label clock. A minus sign means earlier.
- Review order warnings and markers sharing a whole second. Shared positions ignore chapters found on just one side. Titles match after Unicode NFC normalization, whitespace cleanup and case folding. Case differences prompt a spelling check. Duplicate matches stop the run so you can disambiguate them. A renamed chapter can appear as two unmatched entries.

Exit codes are 0 for agreement, 1 for findings and 2 for an input error. Agreement cannot confirm the audio, chapter quality or [Apple Podcasts publishing requirements](https://podcasters.apple.com/support/5482-using-chapters-on-apple-podcasts). The script reads local text only and sends nothing online.

Free for personal and commercial use. AI-assisted development. Independent of Audacity and Apple.
