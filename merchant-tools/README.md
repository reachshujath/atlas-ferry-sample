# Tools for shop teams

| When you need to… | Open this tool | What you get |
| --- | --- | --- |
| Review the alternative text in a product gallery | [Image Copy Review](image-copy-review/README.md) · Free | A printable worksheet from saved HTML pages, with an image reference and room for revised wording. |
| Resolve differences between two physical stock counts | [Second Count](second-count/README.md) · Free | A reconciliation sheet for two bin-and-SKU count files. |
| Find repeated or incomplete product options in a feed | [Feed Families](feed-families/README.md) · Free | Check groups in a prepared CSV or TSV, including custom options like memory. |
| Pick orders without losing the shopper's size, colour or SKU | [Variant Picklist for WooCommerce](https://reachshujath.itch.io/variant-picklist) · $7 minimum | Print by bin or order from a CSV or TSV. [Check your export against four sample lines](#will-my-order-export-work) before buying. |
| Check shipping classes after a catalogue edit | [Shipping Class Changes](shipping-class-changes/README.md) · Free | Compare two exports by product ID and print the rows that need review. |
| Verify a Shopify redirect import | [Redirect Receipt](redirect-receipt/README.md) · Free | Check a fresh export against the original export and imported rows. Print discrepancies, including changes outside the batch. |
| Check when a WooCommerce sale will end on CSV reimport | [Sale Window](sale-window/README.md) · Free | Compare date-only rows with the intended last day and flag possible next-day workarounds. |
| Check which WooCommerce variation matches first | [Variation Order](variation-order/README.md) · Free | Try a different order offline and find overlapping Any rules, unreachable variations and missing combinations. |
| Check upsells and cross-sells after moving a WooCommerce shop | [Catalogue Links](catalogue-links/README.md) · Free | Resolve each export’s product IDs to SKUs and spot changed or uncertain recommendation targets. |
| Test shelf barcode scans against expected SKUs | [Scan Pair](scan-pair/README.md) · Free | Check sample scans for leading zero differences, ambiguous matches and unexpected products. |
| Check a free shipping promise after a WooCommerce discount | [Shipping Threshold](shipping-threshold/README.md) · Free | Compare the banner and checkout with your zone rule and print boundary tests. |
| Review a WooCommerce download update | [Download Continuity](download-continuity/README.md) · Free | Compare download IDs across two product exports and flag changed file addresses without displaying private URLs. |
| Check prepaid and cash-on-delivery promises by Indian PIN code | [PIN Promise](pin-promise/README.md) · Free | Compare shop and courier CSVs offline, separating explicit refusals from missing evidence. |
| Review a change to shipping zone priority | [Zone Order](zone-order/README.md) · Free | Compare two numeric rule lists and see which postcode intervals change their first match. |
| Check a Shopify inventory CSV before import | [Stock Window](stock-window/README.md) · Free | Compare original, proposed and fresh counts to find stale quantities and wrong-column edits. |
| Plan several offers from the same stock | [Shared Shelf](shared-shelf/README.md) · Free | Allocate whole packs against targets, protect held units and check component shortages. |
| Diagnose mixed-cart Flat Rate shipping in WooCommerce | [Mixed Cart](mixed-cart/README.md) · Free | Compare summed and highest-class charges, then record checkout observations for every pair. |
| Review blank product fields before a Shopify overwrite | [Blank Impact](blank-impact/README.md) · Free | Compare two product CSVs and separate possible clears, omitted columns and missing evidence. |
| Explain a limited free-item coupon | [Coupon Range](coupon-range/README.md) · Free | Check whether a discount fits the eligible units and see when multiple allocations give the same total. |
| Check where returned goods were credited | [Return Echo](return-echo/README.md) · Free | Compare approved restocks with actual credits and separate location errors, net discrepancies and incomplete evidence. |
| Find the fewest dispatch locations for one order | [Origin Plan](origin-plan/README.md) · Free | Check which warehouses can fill the whole order and what to verify before splitting it. |
| Check a fixed-size assortment | [Pack Fit](pack-fit/README.md) · Free | Count feasible mixes under stock and quantity rules and find the fewest changes to a proposed pack. |
| Review WooCommerce categories before a CSV import | [Category Paths](category-paths/README.md) · Free | Check parent paths, spelling variants and possible comma mistakes against an approved list. |
| Split an order into parcels by weight | [Parcel Count](parcel-count/README.md) · Free | Find the minimum parcel count, check the combined weight and print a packing sheet for up to 16 units. |
| Group whole orders for a picking cart | [Batch Stops](batch-stops/README.md) · Free | Compare the current queue with the fewest rounds and the fewest shelf visits under two cart limits. |
| Test a WooCommerce low-stock warning | [Stock Gap](stock-gap/README.md) · Free | See which decreases enter the warning range and which go straight to out of stock. |

## Will my order export work?

Find one order with two different products in your export. Can you see the order number on **both** rows? In this synthetic Variant Picklist example, order `01042` needs a tee from A-02 and two totes from B-04. The totes share one line with quantity 2.

| Bin | Order | Product | SKU | Colour | Size | Qty |
| --- | --- | --- | --- | --- | --- | ---: |
| A-02 | 01042 | Everyday Tee | TEE-NV-M | Navy | M | 1 |
| A-02 | 01043 | Everyday Tee | TEE-BK-M | Black | M | 1 |
| A-02 | 01044 | Everyday Tee | TEE-NV-L | Navy | L | 1 |
| B-04 | 01042 | Canvas Tote | TOTE-NT | Natural | One size | 2 |

**3 orders · 4 pick lines · 5 units.** All four rows were checked against the sample CSV and printable PDF. Keep the leading zeros when comparing order numbers.

- **Ready to compare** — Use a UTF-8 CSV or TSV with one row per physical order line. Include the order number, quantity and either product name or SKU on every row. Include bins and distinguishing options if you need them on paper.
- **Change the export first** — If several products sit in one cell, export individual lines. If you already use [WooCommerce Customer / Order / Coupon Export](https://woocommerce.com/document/ordercustomer-csv-export/), look for **Default – One row per item CSV format**.

Under **Download demo** on [Variant Picklist for WooCommerce](https://reachshujath.itch.io/variant-picklist), the free ZIP includes the CSV, PDF and walkthrough. The $7 minimum edition prints your own exports offline in a desktop browser. It leaves store stock and order status unchanged.

AI assisted with this guide, the example and the software.
