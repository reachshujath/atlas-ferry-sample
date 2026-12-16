# Batch Stops

Which orders should go on the same cart? Compare the current queue with two plans for a small picking team. One minimizes cart rounds. The other minimizes repeat shelf visits. Each order stays together in one tote.

**Free · Offline · Python 3.10+ · Standard library only · Up to 12 orders**

## Try two queues

Use GitHub’s **Download raw file** on [batch_stops.py](batch_stops.py), [queue.csv](queue.csv) and [tradeoff.csv](tradeoff.csv). Put all three in one folder and open a terminal there. On Windows, replace `python` with `py -3` if needed.

```shell
python batch_stops.py queue.csv --slots 2 --capacity 5
python batch_stops.py tradeoff.csv --slots 2 --capacity 5
```

Each cart holds two orders and up to five units across both orders. A shelf shared by orders on one cart counts as **one visit**. Returning to that shelf in another round counts again.

| Example | Current queue | Fewest rounds | Fewest shelf visits |
| --- | --- | --- | --- |
| Alternating shelves | 2 rounds, 4 visits | 2 rounds, 2 visits | 2 rounds, 2 visits |
| Heavier orders last | 3 rounds, 3 visits | 2 rounds, 4 visits | 3 rounds, 3 visits |

In the first example, put 001 and 003 together for shelf A, then 002 and 004 for shelf B. No extra round is needed.

In the second, two orders need two units each from B. Two more need three each from A. Pairing a two-unit order with a three-unit order fills each cart but requires visiting both shelves twice. Look for **rounds -1, visits +1**. Consider whether a return to the packing bench matters more than a repeat shelf stop.

## Prepare your own file

Use anonymous order codes in the order you would normally process them. Use one row for each order and shelf combination. Combine units from the same shelf within one order before running the tool.

```csv
order,shelf,units
001,A-01,2
002,B-04,1
001,B-04,1
```

Here 001 appears first, even though its last row follows 002. Together they need two slots, four units and two stops.

- Keep the header exactly as shown. Use a UTF-8 comma-separated file up to 32,768 bytes. No customer details are needed.
- Use 1–12 orders and 1–32 shelves per order. Codes are case-sensitive and can contain 1–32 ASCII letters, digits, periods, hyphens or underscores. Leading zeros in codes are preserved.
- Count 1–10,000 units per row in whole numbers without leading zeros. Use **--slots** for the number of orders per round (1–12) and **--capacity** for total units per round (1–10,000).
- If an order alone exceeds capacity, the report identifies every blocked order and its excess. It never silently drops an order or splits one across rounds.

## Read the comparison

**Queue** takes whole orders in first-appearance order and starts a new round when the next order would exceed either limit. **Rounds first** breaks ties by shelf visits. **Shelf visits first** breaks ties by rounds. Changes are calculated as plan minus queue. Negative means fewer.

The solver considers every feasible grouping using cached subsets. It shows one solution per objective and counts tied groupings, ignoring permutations of rounds. The two plans can agree. There is no estimate of walking distance, labour cost or time. Check tote size, weight, priority and dispatch deadlines separately. Use orders that can be picked together at one site.

Append `--json` for structured output. The rounds-first result is `optimal` and the other is `visits_first`. Check `status` for `planned` or `order_exceeds_cart`. Both reports exit 0. File and input errors exit 2. Save [test.py](test.py) with the other files and run `python -B test.py` to reproduce the checks.

This independent AI-assisted tool runs locally and makes no store changes. For product-level picking, [Variant Picklist for WooCommerce](https://reachshujath.itch.io/variant-picklist) is a separate $7 minimum tool with a free sample and walkthrough. It uses a different input format.

[Batch picking workflow](https://woocommerce.com/document/woo-picklist/) · [Research on grouping orders](https://www.sciencedirect.com/science/article/pii/S1366554519306477) · [More shop tools](../README.md)
