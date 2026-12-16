# Pack Fit

Can you fill a six-item gift box from today's stock without breaking the quantity rules? Check one proposed assortment, see the smallest adjustment and find out which smaller sizes work if the target is impossible.

**Free · Python 3.10 or newer · Standard library only · Runs offline**

## Try a stationery box

Save [pack_fit.py](pack_fit.py) and [stationery.csv](stationery.csv) in the same folder using GitHub’s **Download raw file** button. Open a terminal there. On Windows you can substitute `py -3` for `python`.

```shell
python pack_fit.py stationery.csv --size 6
python pack_fit.py stationery.csv --size 5
python pack_fit.py stationery.csv --size 6 --json
```

| SKU | Proposed | In stock | Minimum if used | Maximum | Multiple |
| --- | ---: | ---: | ---: | ---: | ---: |
| PEN | 3 | 4 | 2 | 4 | 2 |
| PAD | 3 | 2 | 2 | 4 | 2 |
| CARD | 0 | 2 | 2 | 2 | 2 |

The proposed six items include one pad too many for the shelf. Both odd counts break the pair rule. Three mixes work. The closest is **4 pens and 2 pads**. Take out one pad and put in one pen. That counts as two unit edits across two lines.

At **5 items**, extra stock cannot solve the problem. Every permitted count is even. Reachable smaller packs contain 2 or 4 items. At **10 items**, even the total stock of 8 falls short.

## Use your figures

Copy the example. Keep this exact header and save a comma-separated UTF-8 file of at most 16,384 bytes. Use available stock after reservations.

```csv
sku,proposed,stock,minimum,maximum,multiple
```

- Supply 1–30 unique, case-sensitive codes of 1–48 ASCII letters, digits, periods, underscores or hyphens.
- Use whole numbers without spaces, separators or leading zeros. Proposed quantities may be 0–200, stock 0–10,000 and each rule 1–10,000. Minimum must be at most maximum. Choose a target of 1–200 units.
- Each product is optional. A positive count must meet the inclusive minimum and maximum, fit the available stock and be divisible by the multiple. For a minimum of 3 and a multiple of 2, the first possible positive count is 4. Set the multiple to 1 for single units.

## Read the result

**valid** means the proposal already works. **adjust** gives one exact alternative. **impossible** first checks total stock, then tries the rules without stock limits if there are enough units overall. This separates a shortage of particular products from a size blocked by the rules themselves. Other constraints can still apply when total stock is low.

The planner counts each distinct set of SKU quantities once, regardless of packing order. For each subtotal it keeps the least sum of absolute changes, breaking ties by the fewest changed lines. If several mixes still tie, it shows one and reports how many share that score. No price or preference is assumed. In JSON, `ways` and `best_count` are exact decimal strings. A completed check exits 0 even for an impossible size. Invalid input exits 2.

This AI-assisted planning tool reads your file locally. It assumes independent stock pools and one box. It does not connect to checkout, reserve stock, enforce mandatory components or reproduce a specific plugin. Test your own store separately. For several finished offers drawing from one inventory, see [Shared Shelf](../shared-shelf/README.md).

**Check the calculation** with [test.py](test.py) alongside both example files and run `python -B test.py`. The suite includes comparisons against complete enumeration.

[Merchant question about a fixed total](https://wordpress.org/support/topic/check-sum-of-components/) · [WooCommerce quantity rules](https://woocommerce.com/document/minmax-quantities/) · [More shop tools](../README.md)

For fulfilment after checkout, [Variant Picklist for WooCommerce](https://reachshujath.itch.io/variant-picklist) has a free CSV, PDF and walkthrough to check compatibility. The separate paid tool starts at $7.
