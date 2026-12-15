# Feed Families

**Which products in a family look identical in your feed?** Check a working copy of a product table before sending it to a sales channel. Find product IDs that share a complete option combination, rows missing a value that their siblings supply, and families with no usable options.

[Get feed_families.py](feed_families.py) · [More tools for shop teams](../README.md)

Open the script link and select **Download raw file**. Run it in the folder where you saved it. Requires Python 3.9 or newer, with no extra packages. It reads locally, makes no changes and sends nothing to a store.

## Try it first

```sh
python feed_families.py --demo
```

On Windows you can use `py -3` instead of `python`. On macOS or Linux try `python3`.

| Example | What to check |
| --- | --- |
| Tee 001 and 003 | Both offer navy in M. Check whether they are the same offer or you left out a distinguishing option. Tee 002 is navy in L and stays separate. |
| Tee 004 | Size is blank. Verify the size on the product page. The tool leaves this row out of duplicate comparisons. |
| Phone 005 and 006 | Both are black. Their memory differs, so there is no repeated combination. |
| Bag 007 and 008 | No options supplied. Check whether these products belong together. |
| 009 | Blank group ID. Counted as ungrouped and skipped. |

## Prepare a working copy

Use one row per product offer for one market and language. Keep IDs as text so leading zeros survive. Select only these columns, in any order, with the exact headers below.

* `id` must be unique and filled in. Use `item_group_id` for the shared family identifier.
* Include every relevant standard field from `color`, `size`, `pattern`, `material`, `gender` and `age_group`.
* Split custom properties into separate columns such as `option_memory` or `option_finish`. Use a simple name beginning with a letter after `option_`. Remove unrelated columns. A combined `variant_option` string is unsupported.
* Supply at least one option column. Leave unknown values empty. A dash or “N/A” is treated as an actual value.

Save as UTF-8 comma-separated CSV or tab-separated TSV. Try this CSV as `offers.csv` to reproduce the Tee example.

```csv
id,item_group_id,color,size
001,Tee,Navy,M
002,Tee,Navy,L
003,Tee,navy,M
004,Tee,Rust,
```

```sh
python feed_families.py offers.csv
python feed_families.py "shop export.tsv" --tsv
python feed_families.py offers.csv --json
```

## Read the report

After trimming surrounding spaces, IDs match exactly. Similar group names that differ only by case or Unicode normalization get a separate warning and stay separate. Groups of one are counted as singletons. For larger groups the report compares fields populated anywhere in that family. Values are case-folded and normalized to Unicode NFC. It does not equate synonyms such as M and Medium.

Review the **whole combination** before changing products. A missing dimension across an entire group can hide a real difference. The report cannot infer it. This is a review aid for a prepared table, with no prediction of feed approval. Consult Google Merchant Center guidance on [duplicate variants](https://support.google.com/merchants/answer/12471680?hl=en), [inconsistent attributes](https://support.google.com/merchants/answer/15090496?hl=en) and [grouping options](https://support.google.com/merchants/answer/6324507?hl=en).

**Limits.** Up to 4 MiB, 30,000 products, 24 columns, 64 characters per header and 256 per value. Use printable text without embedded line breaks or tabs. Exit code 0 means the report ran, including when it found issues. Code 2 means an input error. Reports contain IDs, so keep them private.

Version 1.0 · Free offline tool. AI-assisted code and documentation. Tested on synthetic data. Independent of Google and WooCommerce.
