# Role Draw

**Can your opening hand fill three jobs with three separate cards?** A flexible card can make a hand look ready even when two jobs compete for it. Role Draw counts how often this happens, shows an example hand and tests a one-card replacement.

## Try a four-card deck

Save [role_draw.py](role_draw.py) with **Download raw file**. In that folder run Python 3.10 or newer. On Windows use `py` in place of `python3`. No extra packages or internet access required.

```sh
python3 role_draw.py --demo --swap=-:B
```

Imagine a crew needs a navigator (A), a cook (B) and a medic (C). One crew member can navigate or cook (AB). A dash means the card fills none of these jobs. Draw three cards from A, AB, C and a blank.

| Hand | Three different people | One person can do several jobs |
| --- | --- | --- |
| A, AB, C | Yes. Assign AB to cooking. | Yes |
| AB, C, blank | No. AB would have to navigate and cook. | Yes |
| A, C, blank | No cook | No |
| A, AB, blank | No medic | No |

The chance of success is **25%** with separate people and **50%** with reuse. Replace the blank with a cook and the separate-person chance rises to **75%**, a gain of 50 percentage points. The deck size stays fixed.

## Test your own design

Pick three roles and count each physical card **once** under its full tag. Use A, B, C, AB, AC, BC, ABC or a dash. A card that can fill A and B goes in AB alone. Count all copies. Omitted tags have zero copies.

```sh
python3 role_draw.py --deck A=3,B=4,C=6,AB=2,ABC=1,-=24 --hand 5 --swap=-:AC
```

This compares 658,008 possible five-card hands from 40 cards in each deck. Replacing one blank with AC increases separate-card success from **15.5481% to 19.4060%**. The fraction needing reuse also increases, from 12.4290% to 13.0520%. Use both numbers when deciding whether the change suits your rules.

- Leave out `--swap` for a single deck. Use `--swap=AB:C` to remove one AB and add one C. Write `--deck=-=4,A=1,B=1,C=1` if a blank count comes first.
- **Only with reuse** measures the extra hands that succeed if a single card may cover several roles. **Reuse allowed** already includes the separate-card successes. Add only separate cards, only with reuse and missing a role to get 100%.
- Fractions are exact. Displayed percentages are rounded. Add `--json` for counts and example hands. Divide each count by `hands` for its probability. Example hands are possible cases, not random draws.

## What the numbers assume

One uniformly shuffled deck of 1–300 cards. Draw 1–15 without replacement, up to the deck size. Each of three roles is needed once. No redraws, tutors, costs or other interactions.

The calculation groups physical copies by tag and weights each selection by the number of ways to draw it. It tracks all role assignments that remain possible as cards are added. A hand counts once even if several assignments work.

For context, [this deck calculator](https://github.com/SeyTi01/ygo-advanced-probability-calculator-web) discusses overlapping roles in a specific game. Role Draw uses only abstract tags so you can test a prototype before naming the cards.

Free · Version 1.0 · AI-assisted development · [More tabletop tools](../README.md)
