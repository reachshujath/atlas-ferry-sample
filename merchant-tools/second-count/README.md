# Second Count 1.0

Compare two independent shelf counts by bin and SKU and print the rows that need checking. Works offline with Python 3.8 or newer and the standard library. Free for personal and commercial use.

Download [recount.py](recount.py) using GitHub’s **Download raw file** control. In the folder where you saved it, try the sample:

```sh
python recount.py --demo --html sample-recount.html
```

Open the new HTML file in a browser and print it. The example has one agreement and three rows to check. Blue-M has two different counts. Red-L and New-S each appear in only one file. **Missing** means the counter did not record that bin and SKU. An explicit zero is a count.

For your own stocktake, give each counter a separate UTF-8 CSV file with this header and one row per bin and SKU:

```csv
bin,sku,count
A1,0014,0
B3,Blue-M,8
```

Keep SKU and bin columns as text to retain leading zeros. Record whole units and keep the counters’ results independent. Run:

```sh
python recount.py count-a.csv count-b.csv --html shelf-recount.html
```

Use a fresh HTML filename each time. Fill the verified count column on paper. Omit `--html` for a JSON report. Both input files stay on your computer. This utility reads physical counts and makes no store changes.

**Related workflow.** For turning a WooCommerce order export into a bin-sorted picklist, the separate [Variant Picklist listing](https://reachshujath.itch.io/variant-picklist) includes a free preview and a $7 offline edition.

AI-assisted development. Independent of WooCommerce.
