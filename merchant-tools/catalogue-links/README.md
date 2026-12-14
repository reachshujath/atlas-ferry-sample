# Catalogue Links for WooCommerce

**Did your product recommendations survive the move?** Compare two product exports offline. Even if a numeric ID still exists after a migration, it may now point to a different item. Catalogue Links resolves the upsells and cross-sells inside each export, then compares the target SKUs.

## Try a migration in one minute

Open [catalogue_links.py](catalogue_links.py) and choose **Download raw file**. In a terminal in that folder, run the command below with Python 3.9 or newer. On Windows, use `py -3` in place of `python` if needed. The example is built in. No extra packages, plugin or store credentials are required.

```sh
python catalogue_links.py --demo
```

The example compares these two small exports.

**Before**

```csv
ID,SKU,Upsells,Cross-sells
10,BAG,id:20,"ZIP, id:40"
20,PRO,,ZIP
30,ZIP,,
40,STRAP,,
```

**After**

```csv
ID,SKU,Upsells,Cross-sells
91,BAG,id:20,"id:94, ZIP"
20,POUCH,,
92,PRO,,id:999
93,ZIP,,
94,STRAP,,
```

| Finding | What to check |
| --- | --- |
| BAG still names id:20 as its upsell | The target changed from PRO to POUCH. Confirm which item shoppers should see. |
| BAG’s cross-sells changed order and format | Both exports resolve to ZIP and STRAP. No change in membership. |
| PRO now points to id:999 | The after file cannot resolve it. Check the full export before concluding the link is broken. |
| POUCH appears only after | Check whether the exports covered different products. |

## Check your own files

1. Keep a product CSV from before the move and export again after the import. Use matching filters. Include all source and recommended products. Keep IDs and SKUs as text so leading zeros survive.
2. Use comma-delimited UTF-8 files with the English headers `ID`, `SKU`, `Upsells` and `Cross-sells`. Extra columns are ignored. Quote fields containing multiple targets. Use `id:20` for a product ID. A bare `20` means SKU 20.
3. Run the first command for a human-readable report or the second for JSON.

```sh
python catalogue_links.py before.csv after.csv
python catalogue_links.py before.csv after.csv --json
```

Keep each SKU stable across exports. A reassigned SKU can hide a product swap. The tool compares exact case, ignores link order and never writes to either file. It checks saved relationships only. Stock, visibility, extensions and theme behaviour can affect what customers see.

## Resolve incomplete data

- **Changed** means both sides resolved. Lost and gained describe the target sets in these files.
- **Review** means the entire field was excluded from comparison because of an unresolved, repeated, invalid or self-referencing target. The other field remains eligible.
- **Only in before / after** describes file coverage. A filtered export or renamed SKU can explain it.
- **Blank SKUs** stop the run by default. Add `--skip-blank` to exclude and list their IDs. References to those IDs remain uncertain. The tool never assumes that a product ID is stable across stores.
- **Ambiguous identifiers** stop the run. IDs must be unique positive integers without leading zeros. SKUs containing commas, surrounding spaces, control characters or an `id:` prefix are unsupported. Case-only and canonically equivalent duplicates within one file are rejected.

Check the shared SKU and comparable field counts before interpreting a clean result. An empty link cell means no targets in that export. A missing column is an error. Exit status 0 means the comparison ran, including any warnings. Invalid input exits with status 2. Output can contain product identifiers. Keep reports private.

[WooCommerce’s CSV reference](https://woocommerce.com/document/product-csv-importer-exporter/) documents the link fields. A [merchant discussion](https://wordpress.org/support/topic/copying-linked-products-upsells-cross-sells/) describes copying them between products. This independent, AI-assisted tool makes no changes to a shop.

[More tools for shop teams](../README.md) include a variation checker and a separate paid picklist with a free preview for order fulfilment.
