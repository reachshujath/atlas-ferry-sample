# Sale Window 1.0 for WooCommerce CSVs

Did your team enter Monday in the import file to keep a Sunday promotion running through Sunday evening? Check that file before reusing it. Sale Window lists the affected rows, compares them with your intended final day and flags possible next-day workarounds.

[WooCommerce’s December 1 preview of 11.4](https://developer.woocommerce.com/2026/12/01/woocommerce-11-4-pre-release/) describes a change to **date-only sale ends in the built-in product CSV importer**. The earlier rule used 00:00:00 at the start of the date. The announced rule uses 23:59:59 on that date, in site time. Importing the same file again can therefore change the end of a sale. Check which rule your installation uses, including any custom import filters.

## Try the six-row example

Open [sale_window.py](sale_window.py), choose **Download raw file** and open a terminal in that folder. Use Python 3.9 or newer. Windows users can substitute `py -3` for `python`. On macOS or Linux try `python3`. No packages, credentials or store connection needed.

```sh
python sale_window.py --demo --last-day 2026-12-20
```

Expect **3 date-only ends and 5 rows to review**.

| SKU | What to check |
| --- | --- |
| BLUE | The date matches Sunday, December 20. Confirm the importer uses the end of the day. |
| GREEN | December 21 may be an old workaround. Under the announced rule it would include Monday too. Confirm the campaign brief before editing. |
| RED | The start follows the end. Resolve the contradiction first. |
| BLACK | The value includes a time. Review it separately. |
| WHITE | A sale price has no end. Confirm that the offer is open-ended. |

YELLOW has no sale data and stays out of the text report.

## Review your own file

Use a copy of a UTF-8, comma-separated [product CSV](https://woocommerce.com/document/product-csv-importer-exporter/) with the exact English column **Date sale price ends**. Optional columns are **ID**, **SKU**, **Date sale price starts** and **Sale price**. Keep SKUs as text. The script ignores unrelated columns.

```sh
python sale_window.py products.csv
python sale_window.py campaign.csv --last-day 2026-12-20
python sale_window.py products.csv --json
```

Use the second command only on rows for one campaign sharing a final day. Review each ID or SKU against the promotion brief. For recurring imports, verify the result on a staging store before changing the source file. Never subtract a day from every date automatically.

- Only valid, exact YYYY-MM-DD values receive the two time comparisons. The tool flags timestamps, relative dates, whitespace and other formats for manual inspection. It does not emulate the full importer.
- Read the line number as the last physical CSV line of a record. JSON includes all records and preserves Unicode identifiers. Text output escapes non-ASCII characters. Keep reports private.
- Exit codes are 0 for no rows flagged, 1 for review (including matching date-only rows), and 2 for input errors. No files or store records are changed. The tool cannot confirm live prices or scheduled actions.

## After the sale

If your team picks variants from order exports, our separate [Variant Picklist for WooCommerce](https://reachshujath.itch.io/variant-picklist) has a free sample CSV and PDF to check the workflow before buying the $7 minimum download.

Sale Window is free for personal and commercial use. AI-assisted development. Independent of WooCommerce.
