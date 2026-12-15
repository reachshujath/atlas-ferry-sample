# Line Twins 1.0

**Find shared winning lines before printing classroom bingo cards.** Two cards can look different and still win on exactly the same words. Line Twins checks your existing cards and shows one swap that reduces the number of matching line pairs, when possible. Every card keeps its own vocabulary.

[Get line_twins.py](line_twins.py) · [More teaching tools](../README.md)

## Try the weather lesson

Open the script link, select **Download raw file** and open a terminal in its folder. Use Python 3.9 or later. On Windows you can use `py -3` in place of `python`. No packages, account or network connection required after saving the file.

```sh
python line_twins.py --demo
```

Oak's top row and Elm's first column both need **rain, wind and sun**. On Oak, exchange **rain** at row 1, column 1 with **hill** at row 2, column 1. The shared pair count drops from one to zero.

## Check your set

Save this example as `cards.csv` in UTF-8. Each row after the header is one whole card. Enter cells left to right across the first row, then the next row, and so on.

```csv
card,1,2,3,4,5,6,7,8,9
Oak,rain,wind,sun,hill,sea,tree,lake,river,cloud
Elm,sun,snow,sky,rain,star,ice,wind,moon,fog
```

- Use 2–200 cards of one size. Continue the numbered header through 16 for 4×4 or 25 for 5×5. Limit the file to 3 MB.
- Use anonymous card IDs of 1–32 ASCII letters, digits, underscores or hyphens. IDs must be unique even ignoring case. Keep student names out.
- Use distinct printable answers within each card, up to 100 characters each. Quote fields containing commas. Case, surrounding spaces and equivalent Unicode compositions are ignored. Internal spaces matter. Use the same answer ID for clues that count as one call.
- Rows, columns and both full diagonals count by default. Add `--straight` for rows and columns only. For a free centre, put `*` at cell 5 of every 3×3 or cell 13 of every 5×5 and add `--free`. This fixes the centre in place and excludes it from the required calls.

```sh
python line_twins.py cards.csv
python line_twins.py cards.csv --html > review.html
python line_twins.py cards.csv --json
```

For a printable sheet, run the second command in a POSIX shell or Windows Command Prompt and open **review.html** in a browser. Choose a fresh output filename each time. The shell overwrites that file. Keep the report private because it contains card text. The script itself only reads your CSV.

## Apply the change

R and C count from 1. D1 runs from top left and D2 from top right. Check the two marked cells in the before and after grids. Edit a copy of the card, then rerun the check. A move can remove several overlaps while creating another, so review the new groups too.

Three cards sharing a line contribute three pairs. The suggested swap gives the smallest total achievable by swapping two movable cells on **one** card. If several swaps tie, you see one. If none improves the score, consider changing multiple cards. This checks straight lines only. Different lines can still finish on the same call, so choose a tie rule in advance.

[Classroom bingo background](https://bingocardlab.com/classroom-bingo) · Free for teaching and commercial use. AI-assisted development. Synthetic examples.
