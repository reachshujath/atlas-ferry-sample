# Category Paths

Check a WooCommerce product CSV before a bulk import. See where a familiar category sits under a different parent, which labels have several possible matches and where a comma might have split a path in two.

**Free · Offline · Python 3.10+ · No packages or shop login required**

## Try the nine products

Use **Download raw file** on [category_paths.py](category_paths.py), [approved.csv](approved.csv) and [proposed.csv](proposed.csv). Save all three in one folder and open a terminal there. Windows users can substitute `py -3` for `python`.

```shell
python category_paths.py approved.csv proposed.csv
python category_paths.py approved.csv proposed.csv --json
```

Expect **Review 8 of 9 records**. The header is record 1. The first product, record 2, passes. Three examples show why a simple name lookup can miss problems.

| Record | Proposed cell after CSV decoding | What to check |
| --- | --- | --- |
| 3 | `Socks` | Both Kids and Adults have Socks. Confirm the intended parent. |
| 4 | `Gift Boxes, Cards` | Both names exist separately. The reference also has `Gift Boxes > Cards`. Keep the comma for two assignments or use the hierarchy for the child. |
| 5 | `Art\, Paper > pens` | The escaped comma belongs inside the name. Compare the spelling with `Art\, Paper > Pens`. |

## Check your own file

1. Prepare a reviewed list of paths, or use a trusted product export. Include one column named exactly `Categories`. Every ancestor is treated as a known category. A product export may omit empty categories. Add any missing approved paths to the reference copy.
2. Use your proposed product file as the second argument. Both files must use UTF-8, comma-separated columns and the same header spelling. Other columns are ignored. To minimize data, keep only Categories in both copies and preserve row order.
3. Quote a cell containing commas at the CSV level. Within the cell, escape each literal comma with a backslash. For example, this one-column file assigns two categories to a product.

```csv
Categories
"Art\, Paper > Pens, Kids > Socks"
```

4. Inspect each flagged record in your original file. A quoted multiline field is part of a single record. Correct a separate copy, run the check again and test a small import on staging. Back up the store before bulk changes.

## Interpret the report

| Finding | Meaning |
| --- | --- |
| exact | A full path exists after trimming label edges. |
| check_spelling / ambiguous_spelling | One or several full paths match after Unicode NFC normalization, case folding and collapsing spaces. Review spelling variants even if one matches exactly among several. |
| check_parent / ambiguous_leaf | No matching full path. One or several paths share the final name. |
| unlisted | The reference lacks that final name. It may be intentional or the reference may be incomplete. |
| repeated | Same trimmed path appears again in this cell. |
| blank / invalid | Missing category evidence or unsupported syntax in the proposed cell. |

An extra prompt about separate assignments means joining two adjacent paths exactly matches an approved hierarchy. It can appear even for two exact assignments. The utility never joins them automatically. Counts cover individual assignments, or one check for a blank or invalid cell. Review totals count each affected record once.

JSON includes all records needing review, the exact matching prefix length in `known_levels` for parsed issues, up to four candidate examples per issue and the full candidate count. Exit code 0 means a completed report, including findings. Exit 2 means an input error. Blank reference cells are skipped and counted. A reference with no usable paths or a malformed reference path stops the check.

## Scope and limits

Each file can have 4 MiB, 5,000 data records and 256 columns. Use up to 20,000 reference nodes and 10,000 proposed checks. A category cell allows 4,096 characters, 40 assignments, 12 levels per path and 120 characters per label. Use plain labels without control or formatting characters. Only commas may be escaped. The standard Python CSV field limit also applies.

This independent, AI-assisted review checks names against your evidence. It cannot distinguish identical paths with different term IDs, predict slug creation or simulate plugins. It reads local files and prints a report. No uploads or changes to your files. Keep reports private if category names are sensitive.

**Test** by saving [test.py](test.py) beside the three files and running `python -B test.py`.

[Merchant report](https://wordpress.org/support/topic/import-product-duplicates-categories/) · [Built-in CSV format](https://woocommerce.com/document/product-csv-importer-exporter/) · [More shop tools](../README.md)
