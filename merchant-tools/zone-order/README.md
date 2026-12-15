# Zone Order 1.0

**Which postcodes move when you change shipping zone priority?** Compare a current list with a proposed one before editing a WooCommerce store. See exactly where the first matching zone changes, including part of a range. Runs offline with Python 3.9+ and its standard library. No store access or customer records needed.

[Get zone_order.py](zone_order.py) · [More tools for shop teams](../README.md)

## Try a partial overlap

Open the script link, choose **Download raw file**, and open a terminal in the saved folder. On Windows you can replace `python` with `py -3`.

```sh
python zone_order.py --demo
```

The demo moves a local range ahead of a wider metro prefix. Only **500950 through 500999** switch from metro to local. The remaining half already went to local. The four edge strings are 500949, 500950, 500999 and 501000. Use these to plan checks on either side of the change.

## Compare your own lists

Pick **one country and state context**. Include all and only the zones eligible for that geography, in priority order, even zones without shipping methods. Prepare two UTF-8 comma-separated files by hand. Use one row per rule and group each zone's rows together. Here is the demo with an example context label.

**before.csv**

```csv
context,zone,rule
IN_TS,metro,500*
IN_TS,local,500950...501049
IN_TS,other,*
```

**after.csv**

```csv
context,zone,rule
IN_TS,local,500950...501049
IN_TS,metro,500*
IN_TS,other,*
```

```sh
python zone_order.py before.csv after.csv
python zone_order.py before.csv after.csv --width 6 --json
```

| Field | How to enter it |
| --- | --- |
| context | Same label throughout both files. The tool checks labels. You decide which geographic filters apply. |
| zone | Keep one stable ID per zone across both files. Renaming an ID counts as a change. Both labels are case-sensitive and take 1–48 ASCII letters, digits, hyphens or underscores. |
| rule | Use exact digits, a shorter digit prefix ending in `*`, or an inclusive range separated by `...` or `…`. A lone `*` models an eligible zone without a postcode restriction. Include a fallback only if intended. |

Keep leading zeros. Use one width from 1 to 8 digits, default 6. Limit each file to 4,000,000 bytes and 1–20,000 rules. Use the header exactly as shown and omit extra spaces. The first matching row wins. Output goes to the terminal. Exit 0 means comparison complete, including when changes exist. Input errors return 2.

## Decide what to test

- Review totals by old and new zone, then each inclusive interval. `[unmatched]` (JSON `null`) means no row matched in that list. Investigate unexpected gaps or changes before saving.
- Counts cover **possible digit strings**, including unassigned postcodes. Edge probes include endpoints and adjacent strings when in bounds. A neighbour may fall in another changed interval. Find known valid test addresses around these boundaries and check the matched zone and available methods on a test store.
- This model cannot determine shipping availability, order volume, rates, plugin overrides or whether the same zone's settings changed. It omits geographic lookup, letters, spacing, ZIP+4 expansion and country-specific normalization.

[WooCommerce shipping zones](https://woocommerce.com/document/setting-up-shipping-zones/) explains first matches and the built-in warning for covered regions. [Shipping troubleshooting](https://woocommerce.com/document/troubleshooting-core-shipping/) covers overlaps and checkout checks.

Free for personal and commercial use. AI-assisted development. Examples use synthetic rules.
