# Shipping Class Changes

Review which products changed shipping class after a catalogue edit. This free offline tool compares the recorded values by product ID and makes a printable checklist. It needs Python 3.7 or newer and uses only its standard library.

1. Export products from the same WooCommerce store before and after the edit. Use the same filters and include the English columns **ID** and **Shipping class**. Save both as UTF-8 comma-separated CSV files. Extra columns are fine.
2. Save the raw [script](class_changes.py) into the folder with your exports. To try the example first, save [before.csv](before.csv) and [after.csv](after.csv) there too.
3. Run the command below in that folder. On Windows use `py` if preferred. Open the new HTML file locally and check the flagged IDs in WooCommerce.

```
python class_changes.py before.csv after.csv --worksheet review.html
```

In the sample, product 11 goes from bulky to blank. Product 13 appears only in the first export and 15 only in the second. Product 12 has a blank class in both and needs no row. If an ID appears in one file, check the export filters before treating the product as added or deleted. Variations normally inherit their parent's class, so a blank field alone cannot establish an incorrect rate. A parent edit can affect a variation whose own exported row stays identical.

Omit `--worksheet review.html` for JSON output. A blank is an empty string and an absent ID has a null value. Each worksheet requires a new filename. Product data stays on your computer. The tool reads the two exports without changing your store or calculating rates.

AI-assisted development. [WooCommerce shipping classes](https://woocommerce.com/document/product-shipping-classes/) · [Export instructions](https://woocommerce.com/document/product-csv-importer-exporter/).

For the separate task of picking paid orders by variant and shelf location, [Variant Picklist for WooCommerce](https://reachshujath.itch.io/variant-picklist) has a free preview and a $7 minimum for the full tool.
