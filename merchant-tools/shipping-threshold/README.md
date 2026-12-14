# Shipping Threshold

**Your cart promises free shipping. Checkout still shows a charge. Which rule should you check first?**

[Save Shipping Threshold](shipping-threshold.html) using **Download raw file** on GitHub, then open the saved HTML file in a modern browser with JavaScript enabled. No plugin, store login or installation is needed. The worksheet works offline.

## Reproduce a mismatch

The opening example is based on a [merchant report](https://wordpress.org/support/topic/free-shipping-message-is-incorrect-with-coupon-discount/). A cart starts at 105.00 and falls to 94.50 after a discount. The minimum is 100.00. The banner says yes and checkout says no.

- With the minimum applied **after** discounts, checkout matches the rule. The discounted subtotal is 5.50 short. Check how the banner handles discounts. Adding 5.50 of products may still leave a shortfall if the discount also grows.
- Change the basis to **before** discounts. The banner now matches the rule and checkout needs investigation. Verify the actual setting and destination zone before changing anything.

## Check your own cart

1. Select **Start a blank check**. Use one physical cart, one destination and one free shipping method. Find the requirement under the matching WooCommerce shipping zone. A checked *Apply minimum order rule before coupon discount* box means **Before discounts**.
2. Use merchandise subtotals from the same cart, currency and tax basis. Exclude delivery and fees. A normal discount coupon counts as a free shipping coupon only if it also grants that benefit and is valid and applied.
3. Record what the banner promises and whether the free option is **available** at checkout, even if a paid option is selected. Leave unobserved results as **Not checked**. If the coupon status could change the answer, the prediction stays unresolved.
4. Use **Print worksheet** for test cases around your threshold. Try them on a test store without placing orders. Keep a copy before closing the page.

## Manual check

This table assumes a minimum of 100.00 on the configured basis. The first two columns describe the test cart. Pick the column that matches your requirement and compare it with the banner and checkout separately.

| Subtotal | Valid free coupon | Minimum only | Coupon only | Either | Both |
| ---: | --- | --- | --- | --- | --- |
| 99.99 | No | No | No | No | No |
| 99.99 | Yes | No | Yes | Yes | No |
| 100.00 | No | Yes | No | Yes | No |
| 100.00 | Yes | Yes | Yes | Yes | Yes |
| 100.01 | No | Yes | No | Yes | No |
| 100.01 | Yes | Yes | Yes | Yes | Yes |

With no requirement, all six carts qualify under the model. A dash in the generated worksheet means the field is irrelevant.

This worksheet models [WooCommerce’s core rules](https://woocommerce.com/document/free-shipping/) with two-decimal amounts. It does not read your store, validate coupon restrictions or calculate tax. Split shipments, rounding, custom code and other methods may affect the live checkout. Mismatches are leads for investigation.

Free · Version 1.0 · AI-assisted development · [More tools for shop teams](../README.md)
