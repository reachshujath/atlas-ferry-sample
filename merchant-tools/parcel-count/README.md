# Parcel Count

Find the fewest parcels that can carry a small order by weight. Get a packing sheet for each parcel with quantities, spare grams and space to record the measured weight. Check a separate shipment limit if you have one.

**Free · Offline · Python 3.10+ · Standard library only · Up to 16 individual units**

## Pack six stationery items

Use GitHub’s **Download raw file** on [parcel_count.py](parcel_count.py) and [order.csv](order.csv). Save both in one folder and open a terminal there. On Windows, substitute `py -3` for `python` if needed.

```shell
python parcel_count.py order.csv --limit 1100 --tare 100 --shipment 2200 --sheet desk.html
```

Open the new **desk.html** file in a browser and print it. Use a fresh filename on each run. Existing files are protected.

Each parcel allows **1,000 g of goods** after subtracting 100 g of packaging. Packing the biggest items first into the first available parcel would take three parcels. This order fits in two.

| Parcel | Contents | Goods | Packed |
| --- | --- | ---: | ---: |
| 1 | Album, pencil set, one notepad | 1,000 g | 1,100 g |
| 2 | Journal, two notepads | 1,000 g | 1,100 g |

Both are exactly at the limit. **There is no spare weight.** Weigh the actual parcels including filler and labels. Change the allowance if needed. Try lowering the overall cap by one gram.

```shell
python parcel_count.py order.csv --limit 1100 --tare 100 --shipment 2199
python parcel_count.py order.csv --limit 1100 --tare 100 --json
```

The first command flags a 1 g excess despite both parcels fitting individually. The second prints JSON with an unchecked shipment limit.

## Use your order

Prepare one UTF-8 comma-separated file per order from a single dispatch location. Keep this header exactly. Use one row per distinct SKU, with the weight of **one unit** in whole grams.

```csv
sku,quantity,unit_g
TEA,3,600
```

With the same 1,100 g parcel limit and 100 g packaging, three 600 g units weigh 1,800 g in total. Dividing by the available payload and rounding up gives a lower bound of two. Two units together weigh 1,200 g, so each needs its own parcel. The exact minimum is three and the packed shipment weighs 2,100 g.

- **--limit** is the inclusive gross weight allowed per parcel. **--tare** is the packaging weight in each parcel, from zero to less than the limit. Supply both explicitly.
- **--shipment** optionally limits total gross weight including every parcel’s packaging. Omit it if unknown. Weights and limits other than tare are positive whole grams up to 10,000,000.
- Use 1–16 units in total. SKU codes are case-sensitive, with 1–48 ASCII letters, digits, underscores, periods or hyphens. Use ordinary positive integers without leading zeros for quantity and weight. Maximum file size is 8,192 bytes.
- Use **--sheet** or **--json** individually. Without either you get a text report. No customer information is required. Reports contain your SKUs.

## Read the decision

| JSON status | How to use it |
| --- | --- |
| overweight_unit | At least one unit cannot fit even alone. The overweight map gives excess grams per unit for each affected SKU. There is no complete layout. |
| shipment_exceeded | The minimum layout already exceeds the combined limit. More identical parcels cannot reduce total packaging. Use the layout only for diagnosis. |
| packed | A weight-only layout exists. If shipment_limit is null, the combined limit is unchecked. |

A completed check exits 0, including overweight findings. Check the status before using the result. Input and file errors exit 2.

The solver considers subsets of whole units. For each subset it keeps the fewest parcels and then the lightest final parcel, leaving the most room for the next unit. The 16-unit cap bounds the calculation. All parcels use identical limits and packaging. Check dimensions, compatibility, volumetric weight and carrier rules separately. This independent AI-assisted utility never requests rates, accesses your store or buys labels.

Save [test.py](test.py) alongside the two files and run `python -B test.py` to check the example and compare small orders with exhaustive packing results.

[Multi-item shipping question](https://wordpress.org/support/topic/bug-fix-max-weight-limit-not-enforced-for-multi-item-carts/) · [Weight-based grouping](https://woocommerce.com/document/australia-post/) · [More shop tools](../README.md)

For the earlier picking step, [Variant Picklist for WooCommerce](https://reachshujath.itch.io/variant-picklist) offers a free example and walkthrough. That separate paid tool starts at $7 and uses a different input format.
