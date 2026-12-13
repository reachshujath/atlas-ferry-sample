# Note Return 1.0

A reader follows footnote 2, taps **Back**, and lands at reference 1. Both destinations exist, so checking only for missing IDs can miss the mistake. Note Return checks each marked reference for a direct link back from its note.

## Try it without a book

Open [note_return.py](note_return.py) and choose **Download raw file**. In that folder, run this command using Python 3.9 or later. No extra packages are needed. On Windows try `py -3` in place of `python`. On macOS and Linux try `python3`.

```sh
python note_return.py --demo
```

Expect **2 marked references and 1 to review**. The note at notes.xhtml#n2 contains chapter.xhtml#r1. Its caller is chapter.xhtml#r2. In an editor, check the text at both locations before changing the return link to chapter.xhtml#r2.

## Check a manuscript

Use unpacked UTF-8 XHTML source files from one folder. Include the chapter files and their note files together. Quote names that contain spaces. The script reads local files without modifying them or contacting a service.

```sh
python note_return.py chapter.xhtml notes.xhtml
python note_return.py --json chapter.xhtml notes.xhtml
```

Here is a complete passing example. Save it as tide.xhtml and run `python note_return.py tide.xhtml`.

```xml
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
  <head><title>Crossing times</title></head>
  <body>
    <p>Sail at dawn<a id="call1" epub:type="noteref" href="#note1">1</a>.</p>
    <aside id="note1" epub:type="footnote">
      Allow for the tide. <a role="doc-backlink" href="#call1">Return to text</a>
    </aside>
  </body>
</html>
```

## Interpret the results

- **Direct return found** means a link in the target element points to the calling anchor’s own ID. Explicit doc-backlink or epub:type backlink markers take priority. Otherwise the check considers ordinary links there, excluding marked note references. For a shared note, each caller needs a matching link for this test.
- **Check return destination** means no candidate points to that specific anchor. Inspect the listed links. A return to a surrounding paragraph can be intentional. Review it manually.
- **Note target absent** means the target file or ID was missing from the supplied set. Check spelling and include all relevant files before editing.
- Exit status **0** means every marked reference had a direct return, **1** means review findings and **2** means an input error or no marked references. The demo deliberately exits with 1.

## Scope

Only XHTML anchors with epub:type="noteref" or role="doc-noteref" are checked. Give each anchor its own id and put the target id on the individual note container. Use fragment links or sibling filenames with fragments. Avoid base overrides, nested folders, custom DTDs and entity declarations. Limit files to 2 MB each and 16 MB total. Use trusted source files.

This checks links in the supplied markup. It cannot judge the meaning of a note, find unmarked references, validate an entire EPUB, or predict reading-device behaviour. Preview the finished book separately. See [DAISY’s examples](https://kb.daisy.org/publishing/docs/html/notes.html) and [Kindle’s reflowable text guidelines](https://kdp.amazon.com/en_US/help/topic/GH4DRT75GWWAGBTU).

Free for personal and commercial use. Independent project with AI-assisted development.
