"""Stock Window 1.0 | Review Shopify All states inventory changes offline. AI-assisted."""
import argparse
import csv
import io
import json
import sys
from collections import Counter
from pathlib import Path
import re

CURRENT = "On hand (current)"
NEW = "On hand (new)"
LOCKED = tuple(x+" (not editable)" for x in ("Incoming","Unavailable","Committed","Available"))
OPTIONS = tuple(f"Option {i} Value" for i in (1,2,3))


def index(rows, plan=False):
    data = {}
    if not 1 <= len(rows) <= 50000:
        raise ValueError("Use 1 to 50,000 rows")
    for i,row in enumerate(rows,2):
        need = {"Handle", "Location", OPTIONS[0], CURRENT, NEW, *LOCKED}
        if not isinstance(row,dict) or not need <= row.keys() or not all(isinstance(x,str) for x in row.values()):
            raise ValueError(f"Missing or malformed All states fields on row {i}")
        if not plan and row[NEW] != "":
            raise ValueError(f"Expected untouched export on row {i}")
        handle,loc = row["Handle"],row["Location"]
        options = tuple(row.get(c,"") for c in OPTIONS)
        if not handle or not loc or not options[0] or (options[2] and not options[1]):
            raise ValueError(f"Incomplete identity on row {i}")
        if any(x.strip()!=x or not x.isprintable() for x in (handle,loc,*options)):
            raise ValueError(f"Check identity whitespace on row {i}")
        key = (handle,*options,loc.casefold())
        if key in data:
            raise ValueError(f"Ambiguous duplicate on row {i}")
        data[key] = i,row
    return data


def number(s):
    return int(s) if re.fullmatch(r"-?[0-9]{1,12}",s) else None


def audit(original, proposed, fresh):
    base,plan,recent = index(original),index(proposed,True),index(fresh)
    result = []
    for key,(i,row) in plan.items():
        old = base.get(key,(None,None))[1]
        now = recent.get(key,(None,None))[1]
        flags = []
        if old is None:
            flags.append("missing_original")
        if now is None:
            flags.append("missing_fresh")
        if old is not None:
            if old[CURRENT]!=row[CURRENT]:
                flags.append("edited_current")
            flags.extend("edited_"+c.split()[0].lower() for c in LOCKED if old[c]!=row[c])
        if len({r.get("SKU","") for r in (old,row,now) if r is not None})>1:
            flags.append("sku_changed_or_missing")
        status = "no_quantity_request"
        if row[NEW]!="":
            values = [r[CURRENT] if r is not None else None for r in (old,row,now)] + [row[NEW]]
            if row[CURRENT]=="":
                flags.append("missing_guard")
            if any(x is not None and number(x) is None for x in values):
                flags.append("review_non_numeric_or_stocking_state")
            if all(x is not None and number(x) is not None for x in values):
                start,guard,latest,target = map(number,values)
                if start!=latest:
                    flags.append("snapshot_drift")
                if guard!=latest:
                    flags.append("guard_mismatch")
                if target==latest:
                    status = "already_at_target"
                elif target==start:
                    status = "would_restore_old_count"
                else:
                    status = "quantity_change"
            else:
                status = "unresolved"
        result.append(dict(row=i,identity=key,status=status,flags=flags,
                           original=old[CURRENT] if old is not None else None,
                           guard=row[CURRENT],requested=row[NEW],
                           fresh=now[CURRENT] if now is not None else None))
    return result


REQUIRED = {"Handle", OPTIONS[0], "Location", CURRENT, NEW, *LOCKED}
USED = REQUIRED | set(OPTIONS) | {"SKU"}
NOTICE = ("Only proposed rows are covered. Recheck warnings against a fresh export. "
          "Keep Shopify validation enabled. This report cannot predict import success.")


def read_table(path):
    if not path.is_file():
        raise ValueError("Expected a local CSV file")
    with path.open("rb") as stream:
        data = stream.read(16000001)
    if len(data) > 16000000:
        raise ValueError("File exceeds 16 MB")
    reader = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    header = next(reader, [])
    if not 1 <= len(header) <= 100 or len({h.casefold() for h in header}) != len(header):
        raise ValueError("Expected 1 to 100 unique headers")
    if any(not h or h.strip()!=h or not h.isprintable() for h in header):
        raise ValueError("Empty header or unexpected header whitespace")
    missing = REQUIRED.difference(header)
    if missing:
        raise ValueError("Missing All states columns: " + ", ".join(sorted(missing)))
    if OPTIONS[2] in header and OPTIONS[1] not in header:
        raise ValueError("Option 3 requires Option 2")
    for h in header:
        if h not in USED and (h.casefold()=="sku" or
                              (h.lower().startswith("option") and "value" in h.lower())):
            raise ValueError("Unrecognized SKU or option value header")
    fields = [(i,h) for i,h in enumerate(header) if h in USED]
    rows = []
    for row in reader:
        if len(row)!=len(header):
            raise ValueError(f"Wrong field count at CSV line {reader.line_num}")
        if len(rows)>=50000:
            raise ValueError("Maximum 50,000 records per file")
        item = {h:row[i] for i,h in fields}
        if any(len(v)>512 or not v.isprintable() for v in item.values()):
            raise ValueError(f"Long or nonprinting field at CSV line {reader.line_num}")
        rows.append(item)
    if not rows:
        raise ValueError("No data rows")
    return rows


def load_files(files):
    tables = []
    for name,path in zip(("original","proposal","fresh"), files):
        try:
            rows = read_table(path)
            if tables and rows[0].keys()!=tables[0][0].keys():
                raise ValueError("Match option value and SKU columns across all three files")
            index(rows, name=="proposal")
        except (OSError, ValueError, csv.Error) as error:
            raise ValueError(f"{name}: {error}") from None
        tables.append(rows)
    return tables


def demo():
    def make(size, qty, target="", available=None):
        return {"Handle":"tee",OPTIONS[0]:size,"Location":"West","SKU":"00"+size,
                CURRENT:str(qty),NEW:str(target),LOCKED[0]:"0",LOCKED[1]:"0",
                LOCKED[2]:"0",LOCKED[3]:str(qty if available is None else available)}
    return ([make("S",8), make("M",4), make("L",6), make("XL",9)],
            [make("S",8,8), make("M",4,available=7), make("L",6,0), make("XL",9,7)],
            [make("M",4), make("L",6), make("S",5), make("XL",7)])


def report(tables):
    rows = audit(*tables)
    base = index(tables[0])
    for r, proposal in zip(rows,tables[1]):
        previous = base.get(r["identity"])
        r["identity"] = (*r["identity"][:-1], proposal["Location"])
        r["protected_edits"] = {
            col: [previous[1][col],proposal[col]] for col in LOCKED
            if previous and previous[1][col]!=proposal[col]}
    return dict(rows_checked=len(rows), flagged_rows=sum(bool(r["flags"]) for r in rows),
                statuses=dict(Counter(r["status"] for r in rows)),
                warnings=dict(Counter(f for r in rows for f in r["flags"])),
                notice=NOTICE, rows=rows)


def show(data, only_flags):
    print(f"Stock Window | {data['rows_checked']} proposed rows | {data['flagged_rows']} flagged")
    print("   ".join(f"{k}: {v}" for k,v in data["statuses"].items()))
    print(NOTICE)
    def value(x):
        return "[missing row]" if x is None else json.dumps(x,ensure_ascii=False)
    for r in data["rows"]:
        if only_flags and not r["flags"]:
            continue
        ident = " / ".join(value(v) for v in r["identity"] if v)
        print(f"\nRecord {r['row']} | {ident} | {r['status']}")
        print("   ".join(k+"="+value(r[k]) for k in ("original","guard","requested","fresh")))
        if r["flags"]:
            print("REVIEW  " + ", ".join(r["flags"]))
        for col,(a,b) in r["protected_edits"].items():
            print(f"  {col}  {value(a)} -> {value(b)}")


def main():
    cli = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    cli.add_argument("files",nargs="*",type=Path,metavar="CSV",help="original.csv proposal.csv fresh.csv")
    cli.add_argument("--demo",action="store_true",help="check four synthetic rows")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--flags-only",action="store_true",help="show only flagged details")
    mode.add_argument("--json",action="store_true",help="emit the complete report as JSON")
    args = cli.parse_args()
    if (args.demo and args.files) or (not args.demo and len(args.files)!=3):
        cli.error("Use --demo or supply original, proposal and fresh CSVs in order")
    try:
        data = report(demo() if args.demo else load_files(args.files))
    except ValueError as error:
        cli.error(str(error))
    sys.stdout.reconfigure(encoding="utf-8")
    if args.json:
        json.dump(data,sys.stdout,indent=2)
        print()
    else:
        show(data,args.flags_only)


if __name__=="__main__":
    main()
