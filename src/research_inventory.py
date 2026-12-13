from src.research_library import ROOT,KINDS,library
def inventory(root=ROOT,start=2013,end=2026):
    result=[]
    for kind in KINDS:
        try:
            rows=library(kind,root)
            years=sorted({int(r["date"][:4]) for r in rows})
            markets=sorted({r["market"] for r in rows})
            priority={}
            if kind=="crp":
                for name in ("Brazil","Russia","India","China","South Africa"):
                    present={int(r["date"][:4]) for r in rows if r["market"].casefold()==name.casefold()}
                    priority[name]=[y for y in range(start,end+1) if y not in present]
            result.append(dict(kind=kind,observations=len(rows),markets=len(markets),years=years,missing_years=[y for y in range(start,end+1) if y not in years],sources=sorted({r["source"] for r in rows}),methods=sorted({r["method"] for r in rows}),brics_missing=priority,status="Structural validation only" if rows else "No installed data"))
        except (ValueError,OSError) as exc:
            result.append(dict(kind=kind,status="Invalid dataset",error=str(exc)))
    return result
