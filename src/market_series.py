"""Source-labelled market observations; no fabricated historical series."""
import csv
import io
import math
from datetime import date

def market_series(raw, kind):
    if kind not in ("erp","crp","beta"):
        raise ValueError("Unknown series type")
    if len(raw)>2_000_000:
        raise ValueError("CSV exceeds 2 MB")
    reader=csv.DictReader(io.StringIO(raw.lstrip("\ufeff")))
    required={"date","market","value","source","method"}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError("Required columns: date,market,value,source,method")
    rows=[]
    seen=set()
    for row in reader:
        d=date.fromisoformat(row["date"]).isoformat()
        market=row["market"].strip()
        source=row["source"].strip()
        method=row["method"].strip()
        value=float(row["value"])
        if not market or not source or not method or not math.isfinite(value):
            raise ValueError("Every observation requires finite value, market, source and method")
        if kind in ("erp","crp") and not 0<=value<=1:
            raise ValueError("Premiums must be decimal rates between 0 and 1")
        key=(market,d)
        if key in seen:
            raise ValueError("Duplicate market/date observation")
        seen.add(key)
        rows.append({"date":d,"market":market,"value":value,"source":source,"method":method})
    if not rows or len(rows)>10000:
        raise ValueError("Provide 1 to 10000 observations")
    return sorted(rows,key=lambda r:(r["market"],r["date"]))
