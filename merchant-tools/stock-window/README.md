# Stock Window 1.0

**Did stock change while you edited the spreadsheet?** Compare your original Shopify **All states** inventory export, your proposed update and a fresh export. See which variants moved, where a read-only column was edited and which requested counts already match. Runs offline using only Python 3.9+ and its standard library.

[Get stock_window.py](stock_window.py) · [More tools for shop teams](../README.md)

## Try four T-shirts

Open the script link, choose **Download raw file**, then open a terminal in the saved folder. On Windows you can use `py -3` in place of `python`.

```sh
python stock_window.py --demo
```

The example flags three of four records. Review the figures as absolute on-hand quantities.

| Size | Original | Proposal current | Requested | Fresh | What to check |
| --- | ---: | ---: | ---: | ---: | --- |
| S | 8 | 8 | 8 | 5 | The request would restore an older quantity if applied. Check the intervening movement. |
| M | 4 | 4 | blank | 4 | Someone changed Available from 4 to 7. There is no on-hand request. |
| L | 6 | 6 | 0 | 6 | Zero is an explicit request. Confirm the intent to clear stock. |
| XL | 9 | 9 | 7 | 7 | Target already reached. The proposal still expects 9. |

## Review a real batch

1. Keep an untouched **All states** export as `original.csv`. Edit a copy called `proposal.csv`. Keep **On hand (current)** intact. Enter desired counts in **On hand (new)**. Leave that field empty where no quantity change is intended.
2. Export **All states** again from the same store as `fresh.csv`. Include every proposed variant and location. Use the same option columns and SKU column selection in all files.
3. Run the first command for a complete report. The other commands filter details or produce structured output.

```sh
python stock_window.py original.csv proposal.csv fresh.csv
python stock_window.py original.csv proposal.csv fresh.csv --flags-only
python stock_window.py original.csv proposal.csv fresh.csv --json
```

**Read the warnings even when the target matches.** The guard is the proposal's current count. A guard mismatch means it differs from the fresh export. Snapshot drift means the original and fresh counts differ. Neither reveals the cause. Reconcile the movement and confirm the target against an up-to-date export. Keep Shopify's own validation enabled.

- An edited current count or changed noneditable field indicates a difference from the original. Check the spreadsheet columns before proceeding.
- For missing rows, SKU discrepancies or unresolved quantities, verify identity, export scope and stocking state manually. Missing values never become zero.
- Each record number counts the header as 1. Only proposal rows are reviewed. Exit 0 means the review ran, even when flags exist. Input errors return 2. The script prints locally and writes no files. Keep reports private.

## Supported input

Use comma-separated UTF-8 with English headers. Each file may have 1–50,000 data rows, up to 100 columns and 16,000,000 bytes. Avoid blank records and duplicate headers. Checked fields must be printable, at most 512 characters each.

- Match on `Handle`, `Option 1 Value`, any `Option 2 Value` and `Option 3 Value`, and `Location`. Locations ignore case. Other key fields must match exactly. Use unique combinations and retain leading zeros. SKU is a cross-check only.
- Include `Incoming (not editable)`, `Unavailable (not editable)`, `Committed (not editable)`, `Available (not editable)`, `On hand (current)` and `On hand (new)`. Both untouched exports must have blank new quantities.
- Quantity comparisons cover integers with up to 12 digits, including negatives. Stocking transitions such as `Not stocked` require manual review. Other fields, including bins and dimensions, are outside scope.

This tool has no store connection. Stock can change again. It cannot confirm the correct physical quantity or predict import success. See [Shopify's inventory CSV guide](https://help.shopify.com/en/manual/inventory-and-locations/setup/inventory-csv) and [a merchant's experience with wrong-column edits](https://community.shopify.com/t/inventory-import-via-csv-file-does-not-update-quantities-no-errors/15315/20).

Free for personal and commercial use. Independent, AI-assisted tool tested with synthetic data.
