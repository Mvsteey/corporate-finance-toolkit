"""Valuation sensitivities and historical statement diagnostics."""
from dataclasses import replace
from src.dcf import forecast, present_value, value

def sensitivity(a, rates, growth_rates):
    rows=[]
    for rate in rates:
        row=[]
        for growth in growth_rates:
            try:
                flows=forecast(replace(a,terminal_growth=growth))
                pv,tv=present_value([r["fcff"] for r in flows[:-1]],rate,growth,flows[-1]["fcff"])
                row.append((pv+tv-a.debt+a.cash)/a.shares)
            except ValueError:
                row.append(None)
        rows.append(row)
    return rows

def bridge(a):
    r=value(a)
    return [r["pv_forecast"],r["pv_terminal"],-a.debt,a.cash,r["equity_value"]]

def historical_metrics(rows):
    result=[]
    previous=None
    for row in sorted(rows,key=lambda r:r["end"]):
        r=dict(row)
        revenue=r.get("revenue")
        def ratio(key):
            return r[key]/revenue if revenue and r.get(key) is not None else None
        r["revenue_growth"]=revenue/previous-1 if revenue is not None and previous else None
        r["ebit_margin"]=ratio("ebit")
        r["net_margin"]=ratio("net_income")
        r["capex_ratio"]=ratio("capex")
        r["cash_flow_margin"]=ratio("operating_cash_flow")
        r["balance_residual"]=r["assets"]-r["liabilities"]-r["equity"] if all(r.get(k) is not None for k in ("assets","liabilities","equity")) else None
        result.append(r)
        previous=revenue
    return result
