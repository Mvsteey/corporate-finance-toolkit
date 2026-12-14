"""Source-labelled market observations; no fabricated historical series."""
import csv
import io
import math
from datetime import date

def market_series(raw, kind):
    if kind not in ("erp","crp","beta","asset_beta","cash_adjusted_beta"):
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
        market=(row["market"] or "").strip()
        source=(row["source"] or "").strip()
        method=(row["method"] or "").strip()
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

ERP_SOURCE="https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histimpl.html"
# Year-end observations, January 2026 source vintage.
ERP_VALUES={2013:4.96,2014:5.78,2015:6.12,2016:5.69,2017:5.08,2018:5.96,2019:5.20,2020:4.72,2021:4.24,2022:5.94,2023:4.60,2024:4.33,2025:4.23}
def historical_erp():
    return [{"date":f"{year}-12-31","market":"US (mature-market benchmark)","value":value/100,"source":ERP_SOURCE,"method":"Implied ERP (FCFE)","vintage":"January 2026","verification":"Unverified transcription"} for year,value in sorted(ERP_VALUES.items())]

def industry_benchmarks(kind):
    if kind not in ("beta","asset_beta"):
        raise ValueError("Select levered or unlevered beta")
    rows=[]
    for region,page,items in [
        ("US","Betas.html",[("Advertising",52,1.21,.93),("Aerospace/Defense",79,.95,.85),("Air Transport",23,1.19,.70),("Apparel",35,.94,.76),("Auto & Truck",33,1.46,1.27)]),
        ("Global","BetasGlobal.html",[("Advertising",419,1.27,.98),("Aerospace/Defense",319,1.23,1.12),("Air Transport",150,.99,.62),("Apparel",1207,.76,.67),("Auto & Truck",165,1.41,1.04)])]:
        for industry,n,levered,unlevered in items:
            rows.append({"date":"2026-01-01","market":region+" / "+industry,"value":levered if kind=="beta" else unlevered,"source":"https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/"+page,"method":"Published levered beta" if kind=="beta" else "Published unlevered beta","vintage":"January 2026 (month-start label)","firm_count":n,"verification":"Unverified transcription"})
    return rows

def coverage_report(raw,kind,start_year,end_year,markets):
    if not 1900 <= start_year <= end_year <= 2100:
        raise ValueError("Invalid annual coverage range")
    if not markets or len(markets)>200 or len(set(markets))!=len(markets):
        raise ValueError("Provide 1 to 200 unique market names")
    rows=market_series(raw,kind)
    result=[]
    for market in markets:
        selected=[r for r in rows if r["market"]==market and start_year<=int(r["date"][:4])<=end_year]
        years={int(r["date"][:4]) for r in selected}
        missing=[y for y in range(start_year,end_year+1) if y not in years]
        result.append({"market":market,"observations":len(selected),"years_present":len(years),"missing_years":missing,"coverage":len(years)/(end_year-start_year+1),"multiple_observations_per_year":len(selected)>len(years),"sources":sorted({r["source"] for r in selected}),"methods":sorted({r["method"] for r in selected})})
    return {"kind":kind,"start_year":start_year,"end_year":end_year,"markets":result,"verification":"Structural checks only; source values not independently verified"}
