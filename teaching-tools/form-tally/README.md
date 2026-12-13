# Form Tally

Which wrong answer did the class pick most often? If you shuffled both questions and choices on paper, adding the columns straight across can hide that answer. Form Tally combines anonymous counts from two or more versions of a four-choice quiz and reports every choice in the original order.

**[Get form_tally.py](form_tally.py)** using GitHub’s Download raw file button. Open a terminal in the folder containing the script. Use Python 3.9+ with no extra packages. On Windows you can substitute `py -3` for `python`.

```sh
python form_tally.py --demo
```

## Try your own counts

Save this as UTF-8 `totals.csv` and replace the rows with aggregate counts. Keep names, student IDs and individual responses out of the file.

```csv
form,position,item,order,key,A,B,C,D,blank
Blue,1,Area,ABCD,B,2,6,1,0,1
Blue,2,Ratio,ABCD,A,4,4,1,1,0
Gold,1,Ratio,BDAC,A,1,0,3,0,1
Gold,2,Area,BACD,B,4,0,0,1,0
```

- **form** identifies the printed version. **position** runs from 1 to the number of items on that form. Use **item** for the same question across all versions. Labels are case-sensitive.
- **order** gives the original letters in displayed A, B, C, D order. For Gold’s Ratio question, BDAC means displayed A is original B, B is D, C is A and D is C. The three marks in displayed C therefore count toward original A.
- **key** is always the original correct letter. Enter **A through D** as printed counts on this form. Include a **blank** count, even when zero.
- Use whole numbers of up to nine digits. Each form needs a consistent positive number of papers across items, including blanks. Different forms can have different numbers of papers. Every form must include each item exactly once.

```sh
python form_tally.py totals.csv
python form_tally.py totals.csv --json
```

```text
Original choices | Correct percentages include blanks
Area  A=2  B=10  C=1  D=1  blank=1  |  key B  10/15 (66.67%)
Ratio  A=7  B=5  C=1  D=1  blank=1  |  key A  7/15 (46.67%)
```

For Ratio, five papers chose the same distractor B. Review that choice in class. Each paper carries equal weight, so the denominator is all 15 papers, including the blank. Percentages are rounded to two decimals.

## Before relying on the result

Check one shuffled item by hand against each printed form. A valid but incorrect mapping or a question omitted from every form cannot be detected. Resolve multiple marks separately before preparing counts. Use only equivalent items with one correct answer. This tool supports teaching review and does not assign individual grades or test whether versions are equally difficult.

The script reads locally and prints to the terminal. Invalid data exits with status 2 and no partial report. Fix the indicated line or form and rerun.

[Remark’s guide to multiple test versions](https://remarksoftware.com/wp-content/uploads/2021/06/Remark-Quick-Stats-Users-Guide11.pdf#page=26) describes the item mapping problem. This independent, AI-assisted utility takes the simple CSV above. It has no connection to Remark and reads no proprietary files.
