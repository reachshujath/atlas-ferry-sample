# Return Echo

Two units were approved for North. South received both inventory credits. The total looks right, but the next order may go to the wrong warehouse.

Return Echo compares approved restocks with positive inventory credits by return, SKU and location. It highlights imbalances, identifies the event IDs to inspect and keeps incomplete evidence separate. Free, offline, AI-assisted and independent of Shopify. No store access or stock changes.

## Try the five cases

Download [return_echo.py](return_echo.py) and [returns.csv](returns.csv) using GitHub’s **Download raw file** button on each page. Save both in the same folder. Open a terminal there and use Python 3.10 or later (`py` on Windows if needed). No packages required.

```sh
python return_echo.py returns.csv
python return_echo.py returns.csv --exceptions
python return_echo.py returns.csv --json
```

| Example | Finding | What to check |
| --- | --- | --- |
| R01 | Two location offsets, net zero | Check North and South against the receiving slip. |
| R02 | One excess unit | Inspect p2 and p3. Did two processes credit one tee? |
| R03 | Incomplete | Get the posting history. The missing confirmation prevents a shortage claim. |
| R04 | Balanced | Two separate credits of one unit match two approved units. |
| R05 | One short | A complete history confirms no credit. Check timing before acting. |

## Prepare a review

1. Pick a closed period and one inventory system. Collect the final approved sellable quantities and destinations from inspected returns. Separately collect actual positive credits for those returns in that system through the same cutoff. Allow time for delayed postings.
2. Copy the sample header to a new UTF-8 CSV. Use local aliases instead of personal or customer information. Preserve leading zeros and use identical codes on both sides. This is a prepared worksheet, not a native export.
3. Add one row per approved line or actual credit. Use a unique event ID per row. Keep a private key back to source records. Never combine mirrored shop and warehouse logs as separate credits.
4. For each return and SKU add one confirmation row per side **only when you have checked every location for that side**. Leave location empty and enter 0 units. A complete side with no events needs its confirmation too. If unsure, omit that confirmation. The order of rows does not matter.

```csv
event,return_id,sku,location,kind,units
A11,R42,001,North,approved,2
P19,R42,001,South,posted,3
C01,R42,001,,approved_end,0
C02,R42,001,,posted_end,0
```

Here North is short two and South has three excess credits. Two units offset across locations and **one** remains as net excess. The report cannot tell which particular units moved. A repeated event ID stops the review so a repeated export line cannot silently inflate totals.

## Read the result

Delta is posted minus approved at each location. Location offsets equal the smaller of total positive and total absolute negative deltas within that return and SKU. Remaining units are net excess or net short. There is no cancellation across returns or SKUs. Incomplete groups display recorded amounts only, with unavailable comparisons shown as ? or JSON null. A group with no records or markers at all is invisible.

Use `--exceptions` to hide balanced details or `--json` to retain full machine-readable results. Keep reports private. Exit 0 means the review ran, including findings. Exit 2 signals input errors.

Use up to 20,000 rows excluding the header and 5,000,000 bytes including the header. IDs and locations are case-sensitive, 1–48 ASCII letters, digits, dots, hyphens or underscores. Use approved or posted with whole units 1–1,000,000 and no leading zeros. Only approved_end and posted_end take zero.

Exclude cases with reversals, transfers or pending adjustments that require a full stock ledger. The tool cannot verify completeness, prove duplicate posting, assess refunds or establish physical stock. Check source records before making corrections.

For self-tests save [test.py](test.py) beside the sample and script and run `python -B test.py`.

[Shopify return processing](https://help.shopify.com/en/manual/fulfillment/managing-orders/returns/processing-returns) · [Merchant issue](https://community.shopify.com/t/restocking-and-incorrect-inventory/201924) · [More tools for shop teams](../README.md)
