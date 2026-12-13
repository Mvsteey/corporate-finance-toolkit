"""Explicit-column archive workbook normalizer. No imputation."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import pandas as pd
from src.market_series import market_series

def normalize(path, sheet, header, market_column, value_column, vintage, source, kind, unit, region=""):
    frame=pd.read_excel(path,sheet_name=sheet,header=header)
    if market_column not in frame or value_column not in frame:
        raise ValueError("Column mapping not found; inspect original workbook")
    rows=[]
    missing=[]
    for i,row in frame.iterrows():
        name=row[market_column]
        value=row[value_column]
        if pd.isna(name):
            continue
        name=str(name).strip()
        if pd.isna(value):
            missing.append(name)
            continue
        try:
            if isinstance(value,str) and value.strip().endswith("%"):
                if unit!="percent": raise ValueError("Percent string requires percent unit")
                value=float(value.strip()[:-1])/100
            else:
                value=float(value)/(100 if unit=="percent" else 1)
        except (ValueError,TypeError) as exc:
            raise ValueError(f"Non-numeric observation: {name}") from exc
        rows.append(dict(date=vintage,market=f"{region} / {name}" if region else name,value=value,source=source,method=value_column))
    out=io.StringIO()
    writer=csv.DictWriter(out,fieldnames=["date","market","value","source","method"])
    writer.writeheader()
    writer.writerows(rows)
    market_series(out.getvalue(),kind)
    return out.getvalue(),{"sha256":hashlib.sha256(Path(path).read_bytes()).hexdigest(),"source":source,"sheet":sheet,"header":header,"market_column":market_column,"value_column":value_column,"vintage":vintage,"unit":unit,"region":region,"kind":kind,"rows":len(rows),"missing":missing,"verification":"Structural validation only"}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("workbook")
    p.add_argument("--sheet",required=True)
    p.add_argument("--header",type=int,required=True,help="Zero-based header row")
    for arg in ("market-column","value-column","vintage","source","output"):
        p.add_argument("--"+arg,required=True)
    p.add_argument("--kind",choices=["crp","erp","beta","asset_beta"],required=True)
    p.add_argument("--unit",choices=["decimal","percent"],required=True)
    p.add_argument("--region",default="")
    a=p.parse_args()
    data,manifest=normalize(a.workbook,a.sheet,a.header,a.market_column,a.value_column,a.vintage,a.source,a.kind,a.unit,a.region)
    Path(a.output).write_text(data,encoding="utf-8")
    Path(a.output+".manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
if __name__=="__main__":
    main()
