# Variation Order for WooCommerce

Which price or image could a shopper see if **Navy / Any size** comes before **Navy / M**? This free offline worksheet shows the first matching variation, later matches and missing combinations for one product at a time.

**[Open variation-order.html](variation-order.html)** and use GitHub’s **Download raw file** button. Open the saved HTML file in a recent desktop browser with JavaScript enabled. The example runs immediately. No plugin, login, network connection or store access is needed to run it.

## Try one change

The example has six combinations and two overlaps. ID 102 never wins. Move its entire line above 101 and press **Check combinations**. For Navy / M, 102 should now win and 101 should be listed under **Also matched**. The overlap remains. Black / M is still missing.

## Check a product

1. In **Attributes**, enter each attribute name and all its choices on a separate line. Use a vertical bar to separate fields. For example, enter `Colour|Navy|Black` on one line and `Size|S|M|L` on the next.
2. In **Variations**, enter each eligible variation in admin order, top to bottom. Begin with a unique ID and add one value for each attribute in the order you listed them. For example, `101|Navy|*` means Navy in any size. Use a literal star for Any. A blank field is invalid.
3. Check the combinations. Filter to **Overlaps** for competing rules or **Gaps** for unrepresented options. **Never first** lists IDs that lose every match. Later IDs beyond the first four expand in the table.
4. Try a different order here before making any changes in WooCommerce. Verify affected combinations on your storefront, including price, image and availability.

The worksheet trims spaces at field edges and compares case-sensitive text. Use short, consistent aliases if values contain bars or literal stars. Maximums are 8 attributes, 250 variations, 2,500 combinations, 80 UTF-16 units per field and 50,000 per box. Your edits are temporary. Reloading resets the example.

## Scope

[WooCommerce documentation](https://woocommerce.com/document/variable-product/) explains how the first match applies when variations overlap. A [merchant support discussion](https://wordpress.org/support/topic/issue-with-any-option-in-a-product-variation/) illustrates the problem. Intentional gaps and fallbacks are common. This model does not read your live shop or predict stock handling, hidden variations, extensions or custom sorting. It does not change any products.

## Check the picked item

If Navy / M and Navy / L share the parent SKU, can the picker tell them apart? [WooCommerce can reuse the parent SKU](https://woocommerce.com/document/variable-product/) when a variation has none. Check that your order export shows the selected colour and size on each item row. A SKU alone can’t distinguish those two shirts.

For a printable list, compare your export with the free sample CSV, PDF and walkthrough under **Download demo** on [Variant Picklist for WooCommerce](https://reachshujath.itch.io/variant-picklist). Our separate offline tool starts at $7. It needs a CSV or TSV with one row per item, an order number, quantity and a product name or SKU. It can’t recover options missing from the export.

Independent, AI-assisted worksheet. [More tools for shop teams](../README.md).
