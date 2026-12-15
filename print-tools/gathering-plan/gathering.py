"""Gathering Plan | section boundaries for folded book blocks. AI-assisted."""


def plan(pages, low, preferred, high, avoid=()):
    """Avoid breaks immediately after specified source pages. Pad only at end."""
    if (any(type(n) is not int for n in (pages,low,preferred,high))
            or not 1 <= pages <= 40000 or not 1 <= low <= preferred <= high <= 32):
        raise ValueError("Use 1-40000 pages and 1 <= minimum <= preferred <= maximum <= 32 sheets")
    if not isinstance(avoid,(tuple,list)) or len(avoid)>pages or any(
            type(x) is not int or not 1<=x<pages for x in avoid):
        raise ValueError("Each protected pair needs its first page in 1..pages-1")
    blocked = set(avoid)
    need = (pages+3)//4
    # At each boundary retain the least squared deviation, then fewest sections.
    best = {0:(0,0,0)}
    for end in range(1,need+high):
        if 4*end in blocked:
            continue
        options = []
        for sheets in range(low,high+1):
            start = end-sheets
            if start in best and start<need:
                cost,count,_ = best[start]
                options.append((cost+(sheets-preferred)**2,count,start))
        if options:
            best[end] = min(options)
            if end>=need:
                break
    else:
        raise ValueError("No feasible section plan. Review protected pairs or sheet limits.")
    sections=[]
    final=end
    while end:
        start=best[end][2]
        sections.append(dict(first=4*start+1,last=min(pages,4*end),sheets=end-start))
        end=start
    return dict(blanks=4*final-pages,sheets=final,deviation=best[final][0],
                sections=sections[::-1])


def compare(pages, low, preferred, high, avoid):
    # Validate even when the protected layout is infeasible.
    plain = plan(pages, low, preferred, high)
    if not isinstance(avoid,(tuple,list)) or len(avoid)>pages or any(
            type(x) is not int or not 1<=x<pages for x in avoid):
        raise ValueError("Protected pairs must start between 1 and pages minus one")
    fixed = plan(pages,preferred,preferred,preferred)
    def describe(result):
        return dict(blanks=result['blanks'], count=len(result['sections']),
                    split_pairs=sorted(set(avoid).intersection(s['last'] for s in result['sections'])))
    try:
        selected = plan(pages,low,preferred,high,avoid)
    except ValueError:
        selected = None
    return dict(pages=pages, protected=sorted(set(avoid)), selected=selected,
                fixed=describe(fixed), unrestricted=describe(plain))


def main():
    import argparse
    import json
    import re
    parser=argparse.ArgumentParser(description="Plan sewn sections. A duplex sheet folded once carries four pages.")
    parser.add_argument('pages',type=int,nargs='?',help='number of source pages in reading order')
    parser.add_argument('--sheets',type=int,nargs=3,metavar=('MIN','PREFERRED','MAX'))
    parser.add_argument('--protect',help='comma-separated page numbers, e.g. 16,32 protects 16/17 and 32/33')
    parser.add_argument('--demo',action='store_true')
    parser.add_argument('--json',action='store_true')
    args=parser.parse_args()
    if args.demo:
        if any(x is not None for x in (args.pages,args.sheets,args.protect)):
            parser.error("Use --demo alone or with --json")
        pages,limits,pairs=48,(3,4,5),[16,32]
    else:
        if args.pages is None or args.sheets is None:
            parser.error("Provide pages and --sheets MIN PREFERRED MAX, or use --demo")
        pages,limits,pairs=args.pages,args.sheets,[]
        if args.protect is not None:
            fields=args.protect.split(',')
            if len(fields)>40000 or any(not re.fullmatch('[0-9]{1,5}',x) for x in fields):
                parser.error("Use comma-separated page numbers without spaces")
            pairs=list(map(int,fields))
    try:
        report=compare(pages,*limits,pairs)
    except ValueError as e:
        parser.error(str(e))
    chosen=report['selected']
    if not chosen:
        report['warning']="No valid plan. Widen the sheet range or review protected pairs. Comparisons ignore protection."
    if args.json:
        print(json.dumps(report,indent=2))
    else:
        print("Comparisons without protection (split pairs listed by first page)")
        for key in ('fixed','unrestricted'):
            data=report[key]
            print(f"{key}: {data['count']} sections, {data['blanks']} blanks, split: {data['split_pairs'] or 'none'}")
        if chosen:
            print(f"Selected: {len(chosen['sections'])} sections, {chosen['sheets']} sheets, {chosen['blanks']} blanks at end")
            print("Section   Source pages    Sheets")
            for i,s in enumerate(chosen['sections'],1):
                print(f"{i:7}   {s['first']:5}-{s['last']:<5}    {s['sheets']:4}")
        else:
            print(report['warning'])
    return 0 if chosen else 1


if __name__=='__main__':
    raise SystemExit(main())
