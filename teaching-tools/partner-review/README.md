# Partner Review

**Can you reduce repeat partners without rebuilding your class plan?** Check an existing grouping against several earlier sessions. Partner Review tests every permitted two-person swap between groups, preserves group sizes and shows which repeated pairs would disappear or be introduced.

## Try it with fictional codes

Save [partner_review.py](partner_review.py) using **Download raw file**. In that folder, run Python 3.10 or newer. On Windows you can replace `python3` with `py`. No installation beyond Python or internet connection is needed to run it.

```sh
python3 partner_review.py --demo
python3 partner_review.py --demo --lock P1
```

The demo proposes P1 with P2 and P3 with P4. The first pair met twice and the second once. Swapping P1 and P3 removes both repeated pairs. Lock P1 to its current group and the suggestion changes to P2 and P3.

## Check your plan

Use anonymous codes. Keep the key and reports private. Never include names, contact information, grades or reasons for keeping people apart. Save the example as **groups.csv** in UTF-8, then substitute your own assignments.

```csv
session,group,code
W1,1,P1
W1,1,P2
W1,2,P3
W1,2,P4
W2,1,P1
W2,1,P2
W2,2,P3
W2,2,P5
PLAN,1,P1
PLAN,1,P2
PLAN,2,P3
PLAN,2,P4
```

- Use one row per person present per session. Omit absences. Keep each person's code consistent, including capitalization and leading zeros.
- Use **PLAN** for the proposed session. All other session labels count as history, regardless of row order. Use a different label for every past session. Group labels may be reused in other sessions.
- Include everyone in each group. A group of three contributes three pairs. A solo assignment contributes attendance only.
- Repeat `--lock` to keep specific codes in their groups. Other people may still move into or out of a locked person's group.

```sh
python3 partner_review.py groups.csv
python3 partner_review.py groups.csv --lock P1 --lock P2
python3 partner_review.py groups.csv --json
```

## Read the result

The first score counts proposed pairs that previously worked together. The second adds their prior meetings. The tool minimizes the first number, then the second. Ties go to the first pair in sorted code order. A swap must improve at least one number without worsening the first. The JSON score contains both numbers in that order.

**Check the warnings before moving anyone.** A pair with no recorded session in common has unknown history. Such a pair contributes no recorded repeat and may appear in a suggested swap. Missing sessions can make a swap look better than it is. Confirm attendance and review introduced pairs, accessibility needs and other class constraints yourself.

No allowed improvement means no single permitted swap improved the recorded score. Several moves could still help. The script reads a local file and prints a report. It leaves your plan untouched.

Limits per file are 2 MB, 5,000 data rows, 100 participants in PLAN, 20 people per group and 40 printable characters per field. Blank rows, duplicate assignments and inconsistent case or Unicode spelling are rejected. Input errors exit with code 2.

[Background on repeated pairings and absences](https://www.buddymatcher.co.uk/avoid-repeat-student-pairings) · [More teaching tools](../README.md)

Free · Version 1.0 · AI-assisted development · Tested with synthetic assignments.
