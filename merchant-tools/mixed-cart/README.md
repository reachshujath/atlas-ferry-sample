# Mixed Cart · Flat Rate checkout worksheet

**[Download the worksheet](https://github.com/reachshujath/atlas-ferry-sample/raw/refs/heads/main/merchant-tools/mixed-cart/index.html)** or open [index.html](index.html) and choose Download raw file. Save it as an HTML file and open locally in a modern desktop browser. No account, install or customer data required. The GitHub source view does not run the worksheet.

If posters ship for 5 and books for 3, why does checkout show 10? A base of 2 plus both class costs gives 10. With the same base and only the highest class cost, expect 7. A basket of books alone gives 5 either way.

1. Copy the fixed base and class costs from one WooCommerce core Flat Rate method. Use one currency with two decimal places. Enter each class once. Use a separate line for products without a class if they have an explicit charge. Do not substitute zero for missing settings.
2. Select **Build test carts** after an edit. The example is already built. The highlighted pair gives the biggest difference among two-class tests. The sheet also covers each class alone, every pair and all classes together.
3. On a staging checkout, keep the destination, package and method unchanged. Use one shippable product per named class. Enter the pre-tax shipping line for each basket without submitting an order. Check any mismatch before changing a rule.
4. Print or save to PDF before editing rates or closing. Observations are temporary. The worksheet makes no network requests.

A single-class test cannot separate the two modes. Equal positive fees on two classes still produce different totals. When only one class has a positive fee, both modes always agree.

**Scope** — 2–10 classes, fixed nonnegative amounts through 9999999.99 each, no quantity expressions, fees, tax, multiple packages, coupons or plugin overrides. Check the actual variation’s effective class. This is a manual diagnostic, not a checkout integration. No live shop testing.

[Merchant question](https://wordpress.org/support/topic/shipping-price-10/) · [WooCommerce Flat Rate guide](https://woocommerce.com/document/flat-rate-shipping/) · [More shop tools](../README.md)

For packing after checkout, [Variant Picklist for WooCommerce](https://reachshujath.itch.io/variant-picklist) is a separate $7 minimum product with a free format sample. It is not required here.

Independent and AI-assisted. Version 1.0. Free for personal and business use. Run `node test.cjs` beside the HTML with Node 22 or newer to check the arithmetic and simulated controls. Node is unnecessary for the worksheet.
