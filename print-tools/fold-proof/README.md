# Fold Proof

Use this offline checklist to compare a folded zine proof with its editorial page plan. Start with a UTF-8 text file, one page title per line in reading order. Include the covers. Label deliberate blank pages. Run with Python 3.7 or newer in the folder containing the files.

```
python fold_proof.py sample.txt proof.csv
```

Open the resulting CSV or print it. Sheet 1 wraps around all the others. The left and right columns describe each side as viewed upright. Fold and nest a physical dummy, then tick off the page titles against the proof. Padding goes immediately before the back cover so both covers stay outside. Six sample titles occupy eight folios on two sheets. Works for a single left-bound signature. Prepare printer settings and artwork separately.

For a print-ready worksheet, use an HTML output name. Open it in your browser to print or save a PDF.

```
python fold_proof.py sample.txt proof.html
```

Download the raw [script](fold_proof.py) and [sample titles](sample.txt). On Windows you can substitute `py` for `python`. Keep both files in one folder. The CSV prefixes formula-like titles with an apostrophe for spreadsheet use. The HTML preserves their visible wording. Every output needs a new filename.

Free for personal and commercial projects. AI-assisted development. [Illustrated binding guide, page 12](https://thepublicstudio.ca/files/DIY-No3-Bookbinding-Spreads.pdf#page=12).
