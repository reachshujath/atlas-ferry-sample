# Coupon Range

**Can two free items explain a $24 discount?** Yes, in this cart there are two ways. Two tees cost $24. A cap and a bag also cost $24. The cheapest pair costs $20.50, so a promised “two cheapest free” offer deserves a closer look.

Use this offline checker to investigate a test checkout or prepare a precise support question. It reads eligible lines you supply and shows possible explanations for one 100% item coupon. No store connection, uploads or changes. Free, AI-assisted, independent of WooCommerce.

## Try it in a minute

Save [coupon_range.py](coupon_range.py) and [cart.csv](cart.csv) in one folder using GitHub’s Download raw file control. Open a terminal there with Python 3.10 or later. On Windows you can substitute `py` for `python`. No packages required.

```sh
python coupon_range.py cart.csv --limit 2 --observed 24
python coupon_range.py cart.csv --limit 2 --observed 22
python coupon_range.py cart.csv --limit 2 --observed 20.50 --json
```

| Observed | Finding | Next check |
| --- | --- | --- |
| 24.00 | Ambiguous. Two allocations work. | Compare line discounts and the promised selection rule. |
| 22.00 | Unexplained. The closest totals below and above are 20.50 and 24.00. | Recheck eligibility, taxes, quantities and other discounts. |
| 20.50 | Unique. One cap and one tee fit. | Consistent with cheapest first. A single cart cannot establish the rule. |

## Use your own cart

Copy just the qualifying items to a UTF-8 comma-separated file. Leave out customer information. Use the actual unit price before this coupon, excluding tax. Assign distinct short codes if one SKU occurs at different prices.

```csv
code,unit_price,quantity
CAP,8.50,1
TEE,12.00,2
BAG,15.50,1
```

Enter the positive pre-tax discount amount (or zero), **not the order total**. Use one currency, a decimal point and no symbols or thousands separators. Defaults are USD and two fractional digits. For another currency add e.g. `--currency INR --digits 2` or `--currency JPY --digits 0`. Labels do no conversion. Use whole values in a zero-digit file.

The model makes exactly the smaller of the limit and the eligible unit count free. It counts allocations per line, treating copies on that line as interchangeable. Each total shows one example. Below and above are strictly smaller and larger possible discounts. In JSON, discount is in integer minor units, amount is formatted, and absent results are null. An unexplained observation is a successful review. Input or complexity errors exit with status 2.

Use a single coupon without stacked discounts, shipping, fees, partial percentages, fixed amounts or rounding adjustments. This checker cannot infer eligibility, reproduce plugin selection order or identify an actual discount from a total alone. See [WooCommerce usage limits](https://woocommerce.com/document/coupon-management/) and the [merchant question](https://wordpress.org/support/topic/applying-coupon-to-cheapest-item-in-the-cart/).

## Limits and checks

Up to 8,192 bytes and 30 lines of items. Codes are case-sensitive and use 1–48 ASCII letters, digits, dots, underscores or hyphens. Quantity 1–10,000 each, unit price 1–1,000,000,000 minor units, observed discount up to 100,000,000,000 minor units, limit 1–20, digits 0–3. The exact search stops above 50,000 states per stage or 500,000 transitions. If this happens, design a smaller test checkout and record its own discount.

For self-tests save [test.py](test.py) beside both files and run `python -B test.py`. Tests use synthetic data.

[More tools for shop teams](../README.md) · For packing orders, the separate [Variant Picklist for WooCommerce](https://reachshujath.itch.io/variant-picklist) has a free sample and a $7 minimum for the full product.
