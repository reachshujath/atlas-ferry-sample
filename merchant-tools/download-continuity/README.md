# Download Continuity

**Did the file move, or did the download ID change?** Compare two WooCommerce product exports on your computer. Find which products need a closer look after replacing an ebook, plugin or music file. Free, single file, Python 3.9+ standard library. No upload or store connection.

[download_continuity.py](download_continuity.py) · [More tools for shop teams](../README.md)

## Try it first

Open the script link, use **Download raw file**, then open a terminal in the saved folder. Substitute `py -3` on Windows or `python3` where appropriate.

```sh
python download_continuity.py --demo
```

The synthetic example shows two different edits.

| Product | First | Second | Review |
| --- | --- | --- | --- |
| 101 | Book, ID a, v1.pdf | Book, ID a, v2.pdf | Same ID, address changed. Confirm that the new file is the intended edition. |
| 102 | Guide, ID b, guide.pdf | Guide, ID c, guide.pdf | Old ID absent and new ID added, even though the address matches. Review an earlier order’s permissions. |

Expect **Changed 1**, **Absent 1**, **Added 1**. A slot is the numbered download column group in that export. A dash means there is no corresponding slot for that ID.

## Check your own update

1. Before editing, save a full product CSV using the English WooCommerce core exporter. Keep it untouched. After editing, export again from the **same shop** with the same scope, including variations. Use two separate files. If you have no earlier export, start a baseline for next time.
2. Use UTF-8, comma separators and unique headers. Include `ID` and complete groups like `Download 1 ID`, `Download 1 name`, `Download 1 URL`, numbered consecutively from 1. Other columns are ignored. If these fields are missing, check the export selection and version. Never make up IDs. An export with no numbered groups cannot be compared.
3. Run either command below. Quote paths containing spaces. Keep exports and results private. The report includes product IDs and slot numbers but omits download IDs, names and file addresses.

```sh
python download_continuity.py before.csv after.csv
python download_continuity.py before.csv after.csv --json
```

**Read warnings first.** Filters, different shops or reused product IDs can invalidate a comparison. Each variation is a separate product row. For products present in both exports, matching uses the exact download ID within that numeric product ID. SKU and row order do not affect matching. The text report skips unchanged files. JSON includes them. Changed counts each retained ID once even if its label, position and address all changed. A position-only change can be a simple reorder. Products present on just one side with files are reported separately, outside the added and absent counts.

**What to check next.** [WooCommerce explains how edits and additions affect earlier orders](https://woocommerce.com/document/digital-downloadable-product-handling/). For a questionable change, compare the product’s download rows and the permissions in a relevant past order privately. An identical address can serve different bytes. A retained ID cannot confirm access. This tool reads catalogue data only. It cannot test links, read orders, change permissions, restore files or detect every incompatible export.

## Limits

Per file, allow up to 16 MiB, 50,000 unique positive product IDs (up to 19 digits), 25,000 populated downloads, 99 slots per product and 512 columns. Standard Python CSV field limit applies. A populated slot needs an ID up to 256 characters and a nonblank file address. Blank labels are allowed. Duplicate download IDs on one product stop the run. Exit 2 means invalid input. Exit 0 means the report ran, including reports with warnings.

[Core exporter field definitions](https://github.com/woocommerce/woocommerce/blob/trunk/plugins/woocommerce/includes/export/class-wc-product-csv-exporter.php) · [Merchant discussion](https://wordpress.org/support/topic/access-to-download-files-after-file-update/)

Version 1.0 · AI-assisted development and documentation. Tested with synthetic exports. Independent utility, unaffiliated with WooCommerce.
