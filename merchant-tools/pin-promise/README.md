# PIN Promise

**Can your couriers support the payment choices your shop offers?** Compare the prepaid and cash-on-delivery (COD) promises for each Indian PIN code against up to eight courier lists. Use the review queue before updating your delivery checker.

[pin_promise.py](pin_promise.py) · [More tools for shop teams](../README.md)

Free, offline, Python 3.9+. No additional packages. Reads local CSVs without changing them. No customer details, login, API key or shop connection needed.

## Try the example

Open the script link, select **Download raw file**, then open a terminal in the saved folder. Replace `python` with `py -3` on Windows or `python3` if appropriate.

```sh
python pin_promise.py --demo
```

The demo uses invented flags. It makes no claims about actual delivery to these places.

| PIN | Shop COD | Courier A | Courier B | Next check |
| --- | --- | --- | --- | --- |
| 500001 | yes | no | no | All explicitly no. Recheck the offer and both courier lists. |
| 500002 | yes | no | absent | Unverified. Ask whether the second list covers this PIN before drawing a conclusion. |
| 500003 | ? | no | yes | Shop unknown. Confirm what customers see. |

The prepaid summary shows one PIN with multiple supporting lists and two with just one. A single listed option may need a backup. The tool counts evidence in the supplied lists only.

## Make three small files

Copy each block below into its own UTF-8 CSV. Use a plain text editor. These reproduce the demo.

**shop.csv**

```csv
pin,prepaid,cod
500001,yes,yes
500002,yes,yes
500003,yes,?
```

**first.csv**

```csv
pin,prepaid,cod
500001,yes,no
500002,yes,no
500003,no,no
```

**second.csv**

```csv
pin,prepaid,cod
500001,yes,no
500003,yes,yes
```

```sh
python pin_promise.py shop.csv A=first.csv B=second.csv
python pin_promise.py shop.csv A=first.csv B=second.csv --json
```

## Compare your own lists

1. Use the same effective date, pickup origin, parcel class and service level for every list. Normalize the store’s **actual offers** and each provider’s current flags into the three columns above. For example, [Delhivery documents separate serviceability flags](https://one.delhivery.com/developer-portal/document/b2c/detail/faq), and [WooCommerce stores can configure PIN and COD lists](https://wordpress.org/plugins/sysvora-pincode-cod-checker/). This is an independent check, with no direct integration.
2. Use one row per exact six-digit PIN starting with 1–9. The format check cannot validate a postal allocation. Resolve ranges and overlapping shop rules yourself before export. Enter yes, no or ? for each mode. Use ? when evidence is missing. Blank cells are rejected. Exclude order data and all other columns.
3. Give each distinct courier a short code starting with an ASCII letter, followed by letters, digits or underscores, 16 characters maximum. Quote the entire argument when needed, for example `"A=west zone.csv"`. Codes ignore case. Never pass two extracts from the same provider as separate couriers. The tool rejects repeated paths, duplicate codes and identical normalized courier tables. If two real providers have identical lists, check them separately. Different extracts under different codes cannot prove independent providers.
4. Read **all explicitly no** and **unverified** first. Only a shop yes with no support and no missing evidence is a direct contradiction. A missing courier row or ? leaves that courier unknown. One or more yes entries show listed support even when other entries are unknown. **Not offered** means the shop explicitly says no. Only shop PINs are checked. Confirm eligibility with the carrier before relying on any result.

Text shows up to 100 rows in each review group, with a dash for an empty list. JSON includes every PIN and mode, supporting and unknown codes, and summary counts. Keep output private. Limit each file to 2 MiB and 30,000 data rows. Exit 2 means input error. Exit 0 means the comparison ran, including when it found conflicts.

Version 1.0 · AI-assisted code and documentation. Tested with synthetic data.
