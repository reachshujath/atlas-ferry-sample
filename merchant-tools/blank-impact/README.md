# Blank Impact · Shopify product CSV review

**Which saved product details could disappear on overwrite?** Compare a fresh export with your proposed update offline. A blank Vendor cell can clear a supplier name. Leaving out the Vendor column has a different effect. This tool lists the affected products without printing their old descriptions or vendor names.

[Get blank_impact.py](blank_impact.py) · [Current example](current.csv) · [Proposed example](proposed.csv) · [Shop tools](../README.md)

## Try it without a store

On each file page choose **Download raw file**. Keep the three files together. Open a terminal there and run with Python 3.10 or later, standard library only. On Windows you can replace python with py -3.

```sh
python blank_impact.py current.csv proposed.csv
python blank_impact.py current.csv proposed.csv --json
```

The example matches two products. Tags and SEO description are absent from the proposed header. There are four findings.

| Proposed CSV record | Handle | Finding | What to check |
| --- | --- | --- | --- |
| 2 | tea-set | Vendor is blank | Restore North if the clear was accidental. |
| 4 | linen | Description contains only spaces | Check the edit before import. Trimming can leave an empty field. |
| 4 | linen | SEO title has no baseline column | Get a fuller export before deciding what would change. |
| 5 | mug | Unmatched | Confirm this is a new product or correct its handle. |

Record 3 continues the tea-set variants. Its empty product fields do not indicate a second overwrite. Count CSV records including the header, even when a quoted description spans lines.

## Review your update

1. Save an untouched backup and export the current products again. Compare **current first, proposed second**. This assumes you intend to overwrite matching handles.
2. Review each finding against the source. A missing baseline or an unmatched product means the impact is unknown. If a column has no intended changes anywhere, check dependencies before omitting it. For mixed edits, restore any values you want to keep.
3. Recheck the file and inspect Shopify's import preview. Neither file is modified. Reports contain product handles, so keep them private.

Exit 0 means no findings within scope. Exit 1 means review the report, including for the example. Exit 2 means the comparison failed. JSON uses a null field for unmatched handles. Counts are findings, not unique products.

## Limits

- Checks Vendor, Description, Type, Tags, SEO title and SEO description. Also accepts Handle, Body (HTML), SEO Title and SEO Description as older header names. Use exact headers. Other names are outside the check.
- Requires URL handle and Title. Use lowercase ASCII letters, digits and hyphens for handles up to 255 characters. Keep product rows together. Repeat the handle on continuations and leave Title and all six product fields empty there. Ambiguous repeats stop the review.
- Comma-delimited UTF-8, optional BOM, up to 4 MB per file, 20,000 data records, 200 columns and 255 characters per header. Python's CSV field limit applies, typically 131,072 characters. Split at product boundaries if necessary and include matching baseline products.
- Skips nonblank replacements and products outside the proposal. No comparison of option structures, variants, images, inventory, dependencies, HTML meaning or actual storefront defaults. SEO fields can fall back to other text. This is a review list, not an import safety verdict.
- Independent, AI-assisted, free for personal and business use. Synthetic tests only. No Shopify access required. Run `python -B test.py` with [the tests](test.py) and both examples alongside the script.

[Merchant question](https://community.shopify.com/t/importing-specific-columns-into-product-catalog/1895) · [Shopify product CSV rules](https://help.shopify.com/en/manual/products/import-export/using-csv)
