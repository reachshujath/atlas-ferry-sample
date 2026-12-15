# Gathering Plan

Plan the folded sections (signatures) of a sewn book before imposing the PDF. Choose a range of sheet counts and flag any facing pages you want to keep in the same section. The planner compares the result with fixed-size sections and a layout without those protections.

**Example** · A 49-page manuscript in four-sheet sections takes 16 sheets and leaves 15 blank pages. Allowing three to five sheets per section gives a 4 + 4 + 5 layout, using 13 sheets with just three blanks.

## Try it

Download [gathering.py](gathering.py) using GitHub's **Download raw file** button. Run it in that folder with Python 3.10 or newer. On Windows you can use `py -3` instead of `python`. No extra packages. No file uploads, PDF processing or writes.

```sh
python gathering.py --demo
python gathering.py 49 --sheets 3 4 5
python gathering.py 48 --sheets 3 4 5 --protect 16,32
```

The last command reproduces the demo. A four-sheet section holds 16 pages. Equal sections would split both the artwork on pages 16–17 and the photograph on pages 32–33. Here is a layout that keeps each pair together.

| Section | Source pages | Sheets |
| --- | --- | ---: |
| 1 | 1–12 | 3 |
| 2 | 13–28 | 4 |
| 3 | 29–48 | 5 |

This keeps the spreads away from the joins between sections. It does not place them at the centre fold or guarantee that artwork will line up.

## Plan your book

1. Count the pages in reading order, including intentional blanks. Exclude a separately printed cover. Use positions starting at 1, even if printed page numbers begin later. Each sheet prints on both sides and folds once into four pages.
2. Set `--sheets` to the minimum, preferred and maximum number of sheets **in one section**, in that order. Choose the range for your paper and binding. Use the same number three times to test a fixed size.
3. Optionally supply `--protect` with the first page of each adjacent pair, separated by commas without spaces. Only multiples of four can be breaks with this folding method.
4. Read **Selected** for the plan to use. Each row gives an inclusive source range. Add the reported blanks after the last source page in the final section. Impose each section separately and check a folded proof before printing copies.

**Fixed** uses the preferred size everywhere. **Unrestricted** uses the allowed range. Both comparisons ignore protection and list the first page of each pair they split. If no protected plan exists, widen the range or reconsider the flagged joins. For example, 32 pages with `--sheets 4 4 4 --protect 16` cannot work.

## Limits and method

Accepts 1–40,000 pages and 1–32 sheets per section. Protected positions must be positive, below the page count and entered as up to five digits each. Supply at most one entry per source page. Add `--json` for structured output. Exit codes are 0 for a plan, 1 for an infeasible layout and 2 for invalid input.

The search minimizes trailing blanks first, then the sum of squared differences from the preferred sheet count, then the number of sections. Equal scores may have multiple valid layouts. Check grain direction, creep and thickness separately.

Free for personal and commercial use. AI-assisted development. [More print tools](../README.md)
