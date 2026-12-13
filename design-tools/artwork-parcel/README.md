# Artwork Parcel 1.0

**Will the images travel with the artwork?** Check the ZIP you plan to send to a printer or collaborator. A poster can look fine on your machine while the logo it links to is missing from the handoff. Artwork Parcel compares SVG image references with filenames inside that ZIP, without unpacking the files.

## Try the example

Open [artwork_parcel.py](artwork_parcel.py), choose **Download raw file** and open a terminal in that folder. Use Python 3.9 or later. Windows users can substitute `py -3` for `python`. On macOS or Linux try `python3`. No extra packages required.

```sh
python artwork_parcel.py --demo
```

Expect **3 image elements and 2 to review**. The demo builds an in-memory list of sample files. It uses a placeholder for the photo.

| Position in art/poster.svg | Result | Next step |
| --- | --- | --- |
| 1 | Member listed | The link matches img/Bay View.png. Open the finished design separately to check the actual photo. |
| 2 | Case mismatch | The link says bay view.png. Match capitalization exactly, especially when sending to a different operating system. |
| 3 | Missing | Add img/logo.png at the expected location or embed the logo in the SVG. Rebuild the ZIP and recheck it. |

## Check a delivery

```sh
python artwork_parcel.py "final artwork.zip"
python artwork_parcel.py "final artwork.zip" --json
```

Each number is the image element’s position in document order, starting at 1. Relative paths start at the SVG’s folder. For example, in art/poster.svg the link `../img/Bay%20View.png` points to `img/Bay View.png` at the ZIP root. The program reads both href and older xlink:href attributes and flags conflicting values.

- **Member listed** means an exact, nonempty entry exists. It does not check image content, rendering, file integrity or print suitability.
- **Name collision** means multiple names match after case folding and Unicode normalization. Give the files distinct names and update the artwork. Up to five matching names are shown.
- **Outside parcel** means a relative path climbs above the ZIP root. **Outside scope** includes external, absolute and query-bearing links. Review these manually. The script never fetches linked content.
- **Inline data** and **internal fragments** are reported for review. They are not automatically broken. SVG files without image elements are listed separately.

Use trusted ZIPs with plain UTF-8 SVG files and the SVG namespace. No custom DTDs, xml:base overrides, symbolic links or duplicate filenames. Limits are 5,000 ZIP entries, 8 MB combined SVG source and 20,000 report rows. The check covers SVG image elements only. Fonts, CSS, use elements and other dependencies need separate review. Keep filenames and reports private.

Exit codes are 0 if all inspected image links match listed members, 1 for review or no image elements, and 2 for input errors. A final visual proof on the receiving system is still useful.

[Inkscape’s linking and embedding guide](https://inkscape-manuals.readthedocs.io/en/latest/import-pictures.html) explains why moving a linked image can break the drawing.

Free for personal and commercial use. AI-assisted development. Independent of Inkscape.
