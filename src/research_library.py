"""Local research library: validated CSV panels, no invented observations."""
from pathlib import Path
from src.market_series import market_series
import csv
import io

ROOT=Path(__file__).resolve().parents[1]/"data"/"research"
KINDS=("crp","erp","beta","asset_beta","cash_adjusted_beta")
def library(kind,root=ROOT):
    if kind not in KINDS: raise ValueError("Unknown series type")
    rows=[]
    for path in sorted((root/kind).glob("*.csv")):
        rows.extend(market_series(path.read_text(encoding="utf-8"),kind))
    if not rows: return []
    out=io.StringIO()
    writer=csv.DictWriter(out,fieldnames=["date","market","value","source","method"])
    writer.writeheader()
    writer.writerows(rows)
    return market_series(out.getvalue(),kind)
