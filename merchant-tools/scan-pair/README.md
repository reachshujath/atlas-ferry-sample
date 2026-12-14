# Scan Pair

**Did the till read the product you picked up?** Compare a small set of test scans with the SKUs you expected. See both barcode strings and every matching catalogue SKU before changing any labels.

Save [scan_pair.py](scan_pair.py) using **Download raw file**. In that folder, run the demo with Python 3.10 or newer. On Windows you can use `py` in place of `python3`. No packages, uploads or shop credentials required.

```sh
python3 scan_pair.py --demo
```

## Try a shelf check

1. Export a copy of your catalogue and make a two-column **catalogue.csv**. Keep the original barcode text, including leading zeros. Use a unique SKU per product or variation.
2. Pick a labelled item. Record its expected SKU independently, then scan into a plain text field. Put the result in **samples.csv**. Include repeat attempts and leave a failed scan empty.
3. Save both as UTF-8 comma-separated files with the exact headers below. Avoid spreadsheet auto-formatting.

**catalogue.csv**

```csv
SKU,GTIN
RED,036000291452
BLUE,4006381333931
```

**samples.csv**

```csv
expected_sku,scan
RED,036000291452
RED,0036000291452
RED,36000291452
BLUE,036000291452
```

```sh
python3 scan_pair.py catalogue.csv samples.csv
```

The demo and these examples give **1 exact match and 3 scans to review**.

| Sample | Finding | Next check |
| --- | --- | --- |
| 1 | Exact | The captured text matches a single included SKU. |
| 2 | Padding difference | Both forms pass the digit check and represent the same number. Test whether your till compares literal text. |
| 3 | Invalid scan | Only 11 digits arrived. Check the scanner output and CSV formatting before rescanning. |
| 4 | Different SKU | You expected BLUE but scanned RED. Check the item, label and catalogue mapping. |

**Before trusting a match**, resolve any excluded catalogue rows and shared codes. Ambiguous scans have multiple candidates. An unlisted scan has no match among included rows. An unknown expected SKU may reflect spelling or case. Fix input problems in a copy and repeat the check.

## Scope and options

- Plain GTIN-12, GTIN-13 and GTIN-14 strings only by default. The tool checks ASCII digits, length and the check digit, rejects all zeros, then left-pads to 14 digits for comparison. It never repairs an incomplete scan.
- Eight digits need confirmation. Have the scanner expand UPC-E to GTIN-12 first. Add `--gtin8` **only** when every eight-digit value in both files is a GTIN-8. SKUs are case-sensitive. Omit control characters, scanner prefixes and extra fields.
- Add `--json` for structured results. Exit 0 means a report was produced, even with findings. Input errors exit 2. The script only reads your files and prints results.
- This checks exported text. It cannot confirm GS1 assignment, diagnose hardware, reproduce POS search behaviour or verify unsampled shelves. No store writes or order processing. Tested with synthetic CSVs and published number examples, without physical scanners.

Based on a [merchant report of dropped zeros](https://community.shopify.com/t/why-wont-my-pos-barcode-scan-with-a-leading-zero/135346), [GS1 padding guidance](https://support.gs1.org/support/solutions/articles/43000734355-what-is-the-required-format-of-gtin-in-gs1-edi-standards-) and the [GS1 barcode family chart](https://www.gs1.org/docs/barcodes/GS1_Barcodes_Fact_Sheet-GS_EAN_UPC_family.pdf).

Free · Version 1.0 · Made with AI assistance · [More tools for shop teams](../README.md)
