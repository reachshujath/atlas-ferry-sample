# Shared Shelf

**How many packs can you promise when several offers use the same stock?** Plan a promotion before opening sales. Keep reservations aside, compare whole pack quantities with your targets and see which component would help you raise coverage.

Free for personal and commercial use. AI-assisted. Python 3.10+ with no extra packages. Runs offline, reads two local files and prints a report. No shop login, customer data or inventory changes.

## Try the example

Open [shared_shelf.py](shared_shelf.py), download the raw file and run in its folder with Python 3 (on Windows you can use `py -3` in place of `python`).

```sh
python shared_shelf.py --demo
```

You have 14 tea sachets, two reserved, plus three tins. A twin uses two sachets. A triple uses three and a tin. You want four of each pack.

| Offer | Target | Plan | Sachets used | Tins used |
| --- | ---: | ---: | ---: | ---: |
| twin | 4 | 2 | 4 | 0 |
| triple | 4 | 2 | 6 | 2 |

Both offers reach half their target. Two sachets and one tin remain available. You could use both spare sachets for another twin. That would leave the triple at half, so the planner leaves those sachets unassigned. Three more sachets enable three of each. All four of each require eight more sachets and one more tin.

## Use your own counts

Save comma-separated UTF-8 text with these exact headings. Use one consistent unit per component and count each physical pool once. For stock already net of reservations enter zero held.

**stock.csv**

```csv
pool,physical,held
tea,14,2
tin,3,0
```

**offers.csv**

```csv
offer,target,pool,units
twin,4,tea,2
triple,4,tea,3
triple,4,tin,1
```

Repeat the same pack target for every component of an offer. Units are per pack. Combine repeated components first. Names match exactly including case and leading zeros. Use 1–64 printable characters without surrounding spaces. Quote names containing commas. Counts are whole numbers up to 1,000,000 (1–7 digits). Targets and units must be positive. Held cannot exceed physical. Up to 10,000 pools and 50,000 offer-component rows, 8 MB per file. Remove blank rows.

```sh
python shared_shelf.py stock.csv offers.csv
python shared_shelf.py stock.csv offers.csv --json
```

## Read the result

The planner finds the highest fraction of target that **every** offer can meet together, rounding required packs up. It returns the smallest quantities that reach that fraction. Zero means one of each cannot be made simultaneously. Try removing or changing an offer before concluding the stock is unusable.

- **available** subtracts held stock. **planned** shows component use and **left** shows the available remainder.
- **extra_to_improve** shows additions needed together across all pools for the next improvement. At full coverage this is n/a (JSON null).
- **full_shortfall** measures shortages for the original targets, before allocating any stock.

Use a fresh snapshot and verify shared stock settings before selling. This calculation assumes fixed recipes with no substitutions. It does not optimize profit, forecast demand or reserve stock. See [WooCommerce pack multipliers](https://woocommerce.com/document/custom-stock-quantity-multiplier-for-woocommerce/) for live inventory behaviour.

[More shop tools](../README.md)
