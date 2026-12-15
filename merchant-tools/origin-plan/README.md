# Origin Plan

**Can we fill this order from one warehouse?** In the example, North has every tee and bag, but nobody has counted its caps. South can supply the caps. Check for two caps at North before splitting the order.

Origin Plan finds the fewest dispatch locations needed for one order. It shows which sites can supply the whole order, which fall short and which stock counts could change the answer. Free, offline and AI-assisted. No store access or inventory changes.

## Try the example

Save [origin_plan.py](origin_plan.py) and [order.csv](order.csv) in one folder with GitHub’s **Download raw file** button. Open a terminal there. Use Python 3.10 or later, with no extra packages. On Windows use `py` if needed.

```sh
python origin_plan.py order.csv
python origin_plan.py order.csv --json
```

| Change the CAP count at North | Result |
| --- | --- |
| Leave it as ? | Two locations suffice on confirmed stock. One might suffice. |
| Enter 2 | North alone can cover every line. |
| Enter 0 | Two locations are necessary. North and South work, as do South and East. |

## Prepare one order

Copy this header and replace the site names with eligible locations in your preferred order. Use a UTF-8 comma-separated file. No customer details are needed.

```csv
sku,demand,North,South,East
TEE,3,3,1,2
CAP,2,?,2,1
BAG,1,1,1,0
```

- Combine demand for identical SKUs. Keep different variants separate. Use counts available to this order after other reservations.
- Enter **0** for confirmed none or **?** for unknown. Blank cells are rejected. If a site cannot send a particular product, enter 0 for that combination.
- Include 1–12 locations and 1–100 unique SKUs. Use 1–48 ASCII letters, digits, dots, underscores or hyphens for each code, preserving case. Location names must be unique and cannot be sku or demand.
- Use whole quantities up to 1,000,000 without leading zeros. Demand must be positive. File limit 100,000 bytes.

## Read the result

If you require a single origin, look for **fits**. A **check** site needs confirmation of every amount listed. A **blocked** site already has a known deficit. If no site fits, hold for review under a no-split policy.

The confirmed plan uses only known stock. The hypothetical scenario assumes each unknown can cover the entire demand for that SKU. It reports a lower bound and one example to check. Verify the indicated quantities and rerun. Other options may exist.

| JSON status | Interpretation |
| --- | --- |
| minimum_proven | The confirmed count cannot improve even with generous assumptions. |
| could_reduce | A smaller site set might work after checking stock. |
| unconfirmed | No confirmed allocation covers the order. Missing counts could change that. |
| short | At least one fully counted SKU has insufficient total stock. |

The search checks site combinations in increasing size, breaking ties by column order. Choices count minimum site sets, not ways to divide units. Within the chosen set the tool uses known stock first, then column order. JSON includes the confirmed and optimistic scenarios, with missing plans represented by null. Treat the optimistic allocation as hypothetical. Exit 0 means a completed check, including shortages. Invalid input exits 2.

This model allows quantities to split and treats SKUs independently. It counts origins, not packages, cost or travel time. Exclude shared components, bundles and orders with additional capacity or routing constraints. Check stock freshness and dispatch rules before deciding. It does not reproduce Shopify’s routing engine.

For self-tests, save [test.py](test.py) beside the other files and run `python -B test.py`.

[Merchant question](https://community.shopify.com/t/how-can-i-avoid-split-orders-in-smart-order-routing/303094) · [Shopify routing rules](https://help.shopify.com/en/manual/fulfillment/setup/order-routing/understanding-order-routing) · [More shop tools](../README.md)
