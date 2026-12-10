# Image Copy Review

Turn one or more saved product pages into a printable worksheet for reviewing the words that describe their images. Each row gives the file and line context, an image reference, the current alternative text, and space for a decision. An empty description may be appropriate for a decorative image. Review a product photograph, a linked image and a decorative flourish in the context where each appears.

**Free · Runs offline · Python 3.7 or later · No packages to install.**

1. Open [image_copy_review.py](image_copy_review.py) and save the raw file. Open a terminal in that folder.
2. Try the example. On Windows run the command below. On macOS or Linux replace `py` with `python3`.
3. Open the resulting HTML in a browser. Print it or use the print dialog to save a PDF. Write decisions on the printed sheet or annotate the PDF.

```
py image_copy_review.py --demo --html -o sample-review.html
```

For your own review, save the product pages as UTF-8 HTML and pass their filenames. Quote filenames that contain spaces. Choose a fresh output filename each time.

```
py image_copy_review.py "Blue mug.html" "Red mug.html" --html -o gallery-review.html
py image_copy_review.py "Blue mug.html" -o gallery.json
```

The example has one description to review, one missing attribute and one explicitly empty description. Whitespace-only values get a separate label. The source column identifies the first available lazy-load or ordinary image attribute. Responsive candidate lists stay together. Line numbers refer to the saved file.

The review covers literal HTML img elements. A page saved before its gallery loads can omit images. CSS backgrounds, picture source selection, computed accessible names and text quality require manual inspection. The tool reads local files, makes no network requests and leaves the store untouched. Keep worksheets private if their source paths or descriptions are sensitive.

Developed with AI assistance. [W3C guidance on decorative images](https://www.w3.org/WAI/tutorials/images/decorative/).
