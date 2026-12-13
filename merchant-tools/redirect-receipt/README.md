# Redirect Receipt 1.0

Check a Shopify redirect import before handing a store back to its owner. Compare the original export, the CSV you imported and a fresh export. See which targets agree with the plan and which paths changed outside the batch.

## Try the built-in example

Open [redirect_receipt.py](redirect_receipt.py) and choose **Download raw file**. Open a terminal in that folder. Use Python 3.9 or newer. No additional packages are needed. On Windows you can replace `python` with `py -3`, and on macOS or Linux with `python3`.

```sh
python redirect_receipt.py --demo --html example.html
```

Open example.html in a browser. Expect **four rows to review**. The blue redirect matches. Red still has its old target and green is absent. Two more changes are outside the batch. The campaign destination changed and spare is missing. Check for an incomplete export or another editor’s work before changing anything. Choose a fresh output name each time.

## Check your own import

1. Save a **full** URL redirect export before importing. Keep the exact CSV you import. When the import finishes, export **all** redirects again from the same store. See [Shopify’s export and import instructions](https://help.shopify.com/en/manual/online-store/menus-and-links/url-redirect).
2. Use UTF-8 comma-separated files with exactly two columns, in either order. Each source must appear once at most per file. The example below shows one data row.

```csv
Redirect from,Redirect to
/old-collection,/collections/summer
```

3. Supply your files in this order. Quote paths containing spaces.

```sh
python redirect_receipt.py before.csv batch.csv after.csv --html review.html
```

4. Print the report or save as PDF from your browser. For each flagged row, check the source in the store admin and confirm what the destination should be. Test important storefront URLs separately. Protect the report as you would the exports.

| Result | What to inspect |
| --- | --- |
| Already matched / matches plan | The final value agrees. An already matching value cannot establish whether an import ran. |
| Still old target / different target | Compare the observed target with the planned one and check import errors or later edits. |
| Missing planned path | The source is absent from the supplied final export. Check filters and import completion. |
| Outside batch | A source that the batch did not specify appeared, disappeared or changed target. Confirm whether that was intentional. |

The comparison uses exact text, including case, trailing slashes and URL encoding. It assumes an add/update batch with no planned deletions. Unchanged paths outside the batch are omitted. Partial exports can hide changes or create false alarms. The program cannot detect every filtered export. A header-only baseline requires `--empty-before`. Empty batches and empty final exports are rejected.

Omit `--html review.html` for JSON on standard output. Exit codes are 0 for no differences needing review, 1 for review findings (including the demo), and 2 for input or output errors. The script reads local CSVs and makes no network requests or store changes. It cannot establish which operation caused a difference or whether a URL works online.

Free for personal and commercial use. AI-assisted development. Independent of Shopify.
