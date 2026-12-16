# Stock Gap

Could a bulk sale take a product straight past its low-stock warning? Test one stock decrease at a time and see which quantities would land in the warning range. Built for shop teams reviewing WooCommerce Store Routines.

**Free · Offline · Python 3.10+ · Standard library only**

## Try the nine examples

Use GitHub’s **Download raw file** on [stock_gap.py](stock_gap.py) and [scenarios.csv](scenarios.csv). Save both in one folder and open a terminal there. Windows users can substitute `py -3` for `python`.

```shell
python stock_gap.py scenarios.csv --store-low 3 --out 0
python stock_gap.py scenarios.csv --store-low 3 --out 0 --json
```

Expect nine results, including two entries into low stock and one unknown threshold. With eight units on hand, a low threshold of three and an out threshold of zero, the low range is **1 through 3**.

| One decrease | Units left | Result |
| --- | ---: | --- |
| 2 | 6 | Still above low |
| 5 | 3 | Entered low |
| 8 | 0 | Skipped low and reached out |

Decreases of **5 through 7** enter low. A decrease of eight lands at zero. Raising the low threshold alone cannot make that single step end in the low range. Check how the store handles a separate out-of-stock event.

## Model your own scenarios

Use one row per independent change to a managed stock pool. If several variations share a quantity, use the starting balance and decrease for the pool. Do not count the same movement once per variation. Keep this exact header.

```csv
scenario,before,drop,item_low,parent_low
blue,8,4,-,4
check-blue,8,4,?,4
```

- **scenario** is a unique, case-sensitive label of 1–48 ASCII letters, digits, periods, hyphens or underscores. No customer details are needed.
- **before** is the starting count. **drop** is a positive decrease. The calculated balance can be negative. Rows do not carry over.
- **item_low** takes priority over **parent_low** where a parent applies. The **--store-low** argument supplies the fallback. **--out** applies to every row.
- Enter a number for a known override, a dash for confirmed absent or inapplicable, or a question mark for unknown. Zero is an explicit value in this model. Verify how your store represents a blank before translating it. Blank cells are rejected.
- Use whole numbers from 0 to 1,000,000 without leading zeros. Save UTF-8 comma-separated text up to 128 KiB and 2,000 data rows.

In the first row, the parent threshold of four applies and the balance enters low. In the second, the item setting is unknown. The report withholds the prediction until that setting is checked.

## Read the report

A count at or below the out threshold is out. Above that, a count at or below the effective low threshold is low. Anything higher is above. An entry must start above and end low.

| Event | Interpretation |
| --- | --- |
| entered_low | The decrease reached the warning range from above. |
| skipped_low | A warning range exists, but the decrease went straight from above to out. |
| no_low_band | The decrease reached out from above and the configured thresholds allow no low counts. |
| still_above | The balance stayed above both limits. |
| already_low / low_to_out | The starting count was already low and either stayed low or reached out. |
| already_out | The starting count was already at or below the out threshold. |
| unknown_threshold | A relevant override is unknown. Check the named setting. |

**Drops that enter low** holds the settings fixed and varies the decrease. **Hypothetical low thresholds** holds the decrease fixed and varies the effective low setting. Both intervals include their endpoints. They are test cases, not configuration recommendations. The first drop reaching out is zero if already out. Empty warning bands are counted separately even if the balance remains high.

JSON uses two-element arrays for intervals. For an unknown threshold the entry range is unknown. Otherwise a null range means no solution. A completed report exits 0, including findings. Input errors exit 2.

This independent AI-assisted model assumes one atomic decrease and fixed settings. It cannot verify emails, live triggers, backorders, filters or actual stock status. It never accesses your shop or changes inventory. Verify relevant cases in staging.

Save [test.py](test.py) alongside the example and script and run `python -B test.py` for the checks.

[Store Routines triggers](https://woocommerce.com/document/store-routines/) · [Inventory settings](https://woocommerce.com/document/configuring-woocommerce-settings/products/) · [More shop tools](../README.md)
