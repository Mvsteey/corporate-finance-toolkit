"""Dated research cases and source-aware financing diagnostics."""
from dataclasses import replace, asdict
from html import escape
from io import BytesIO
import pandas as pd
from src.cost_of_capital import calculate, estimate_beta, interest_cost
from src.sec import annual_fact

APPLE_SOURCE="https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240928.htm"
PREMIUM_SOURCE="https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html"
MATURE_ERP=.0423
# Selected numerical estimates, January 2026; not a redistributed source workbook.
COUNTRY_PREMIUMS={"Brazil":.0324,"Russia":.039,"India":.0285,"China":.0091,"South Africa":.039}

# Curated January 5, 2026 observations; not a live feed.
COUNTRY_CATALOG=[["Brazil","Ba1",2.13,3.24],["Russia","NR",2.56,3.9],["India","Baa3",1.87,2.85],["China","A1",0.6,0.91],["South Africa","Ba2",2.56,3.9],["Egypt","Caa1",6.37,9.71],["Ethiopia","Caa2",7.65,11.66],["Iran","NR",6.37,9.71],["Indonesia","Baa2",1.62,2.46],["Nigeria","B3",5.52,8.41],["Ghana","Caa1",6.37,9.71],["Kenya","Caa1",6.37,9.71],["Morocco","Ba1",2.13,3.24],["Germany","Aaa",0,0],["Canada","Aaa",0,0],["Australia","Aaa",0,0],["Japan","A1",0.6,0.91],["France","Aa3",0.51,0.78],["Mexico","Baa2",1.62,2.46],["Poland","A2",0.72,1.1],["Malaysia","A3",1.02,1.55],["Singapore","Aaa",0,0],["Argentina","Caa1",6.37,9.71],["Chile","A2",0.72,1.1],["Saudi Arabia","Aa3",0.51,0.78],["Netherlands","Aaa",0,0],["Norway","Aaa",0,0],["Pakistan","Caa1",6.37,9.71]]
def country_catalog():
    return [{"country":name,"rating":rating,"default_spread":spread/100,"country_premium":crp/100,
             "mature_erp":MATURE_ERP,"as_of":"2026-01-05","source":PREMIUM_SOURCE,
             "verification":"Matched published January 5 2026 table","method":"Unrated estimate" if rating=="NR" else "Rating-based estimate"} for name,rating,spread,crp in COUNTRY_CATALOG]

def apple_returns():
    """Rounded cumulative total return facts, Apple FY2024 10-K, Item 5."""
    levels=pd.DataFrame({"date":pd.to_datetime(["2019-09-27","2020-09-26","2021-09-25","2022-09-24","2023-09-30","2024-09-28"]),
                         "stock":[100,207,273,281,322,430],"market":[100,113,156,131,155,210]}).set_index("date")
    return levels.pct_change().dropna().reset_index()

def apple_beta():
    return estimate_beta(apple_returns(),min_observations=5)

def brics_comparison(a):
    rows=[]
    for country,crp in COUNTRY_PREMIUMS.items():
        scenario=replace(a,erp=MATURE_ERP,country_premium=crp)
        result=calculate(scenario)
        baseline=calculate(replace(scenario,country_premium=0))
        rating,spread={"Brazil":("Ba1",.0213),"Russia":("NR",.0256),"India":("Baa3",.0187),"China":("A1",.006),"South Africa":("Ba2",.0256)}[country]
        rows.append({"country":country,"rating":rating,"default_spread":spread,"mature_erp":MATURE_ERP,"country_premium":crp,
                     "published_total_erp":MATURE_ERP+crp,"country_exposure":a.country_exposure,
                     "equity_risk_addon":a.country_exposure*crp,"wacc_increment":result["wacc"]-baseline["wacc"],
                     "source_date":"2026-01-05","source":PREMIUM_SOURCE,"estimate_note":"Unrated estimate; no published CDS estimate" if country=="Russia" else "Rating-based estimate",**result})
    return pd.DataFrame(rows)

def global_comparison(a, countries):
    """User-sourced country inputs, with no geographic restriction."""
    from datetime import date
    import math
    rows=[]
    for item in countries:
        name=item["country"].strip()
        crp=item["country_premium"]
        source=item["source"].strip()
        as_of=item["as_of"]
        date.fromisoformat(as_of)
        if not name or not source or not math.isfinite(crp) or not 0 <= crp <= 1:
            raise ValueError("Provide a country, source, date and country premium between 0 and 100%")
        scenario=replace(a,country_premium=crp)
        result=calculate(scenario)
        baseline=calculate(replace(scenario,country_premium=0))
        rows.append({"country":name,"mature_erp":a.erp,"country_premium":crp,"country_exposure":a.country_exposure,
                     "equity_risk_addon":a.country_exposure*crp,"wacc_increment":result["wacc"]-baseline["wacc"],
                     "source_date":as_of,"source":source,"estimate_note":"User-supplied; not independently verified",**result})
    return pd.DataFrame(rows)

def debt_facts(payload,opening_end,closing_end,as_of):
    """Strict non-overlapping debt components; missing is not zero."""
    if opening_end>=closing_end:
        raise ValueError("Opening date must precede closing date")
    from datetime import date
    if not 330 <= (date.fromisoformat(closing_end)-date.fromisoformat(opening_end)).days <= 380:
        raise ValueError("Use adjacent annual balance sheet dates")
    rows=[]
    for label,end in [("opening",opening_end),("closing",closing_end)]:
        for component,tags in [("current term debt",("LongTermDebtCurrent",)),("noncurrent term debt",("LongTermDebtNoncurrent",)),("commercial paper",("CommercialPaper",))]:
            try:
                fact=annual_fact(payload,tags,end,as_of,duration=False)
                rows.append({"period":label,"component":component,**fact})
            except ValueError as exc:
                rows.append({"period":label,"component":component,"value":None,"issue":str(exc)})
    try:
        rows.append({"period":"closing","component":"interest expense",**annual_fact(payload,("InterestExpense","InterestAndDebtExpense"),closing_end,as_of)})
    except ValueError as exc:
        rows.append({"period":"closing","component":"interest expense","value":None,"issue":str(exc)})
    df=pd.DataFrame(rows)
    cost=None
    if df.value.notna().all():
        cost=interest_cost(df.iloc[6].value,df.iloc[:3].value.sum(),df.iloc[3:6].value.sum())
    return df,cost

def historical_debt_costs(payload, as_of, years=5):
    """Annual interest expense divided by average opening and closing gross debt."""
    from datetime import date
    date.fromisoformat(as_of)
    if not isinstance(years,int) or not 2 <= years <= 10:
        raise ValueError("years must be between 2 and 10")
    facts=payload["facts"]["us-gaap"]
    ends=set()
    for tag in ("LongTermDebtCurrent","LongTermDebtNoncurrent","CommercialPaper"):
        for row in facts.get(tag,{}).get("units",{}).get("USD",[]):
            if row.get("form") in ("10-K","10-K/A") and not row.get("start") and row.get("filed","9999")<=as_of and row["end"]<=as_of:
                ends.add(row["end"])
    rows=[]
    for opening,closing in zip(sorted(ends)[:-1],sorted(ends)[1:]):
        if not 330 <= (date.fromisoformat(closing)-date.fromisoformat(opening)).days <= 380:
            continue
        detail,cost=debt_facts(payload,opening,closing,as_of)
        if detail.value.isna().any() or cost is None:
            rows.append({"period_end":closing,"average_debt":None,"interest_expense":None,"cost_of_debt":None,"status":"Incomplete SEC facts"})
        else:
            rows.append({"period_end":closing,"average_debt":(detail.iloc[:3].value.sum()+detail.iloc[3:6].value.sum())/2,"interest_expense":detail.iloc[6].value,"cost_of_debt":cost,"status":"Calculated from reported facts"})
    if not rows: raise ValueError("No consecutive annual debt periods found")
    return pd.DataFrame(rows[-years:])

def report_tables(a):
    return {"Summary":pd.DataFrame([calculate(a)]),"Assumptions":pd.DataFrame([asdict(a)]),
            "BRICS scenarios":brics_comparison(a),"Apple annual returns":apple_returns(),
            "Apple beta":pd.DataFrame([apple_beta()]),
            "Sources":pd.DataFrame({"source":[APPLE_SOURCE,PREMIUM_SOURCE],"date":["2024-11-01","2026-01-05"],
            "note":["Rounded annual total returns; five observations only","Selected estimates; Russia unrated; scenarios not country WACC estimates"]})}

def excel_report(a):
    out=BytesIO()
    with pd.ExcelWriter(out,engine="openpyxl") as writer:
        for name,df in report_tables(a).items():
            df.to_excel(writer,sheet_name=name,index=False)
            ws=writer.sheets[name]
            ws.freeze_panes="A2"
            from openpyxl.styles import Font, PatternFill
            for cell in ws[1]:
                cell.font=Font(color="FFFFFF",bold=True)
                cell.fill=PatternFill("solid",fgColor="244D73")
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width=min(65,max(15,max(len(str(c.value or "")) for c in col)+2))
    return out.getvalue()

def html_report(a):
    body="".join("<h2>"+escape(name)+"</h2>"+df.to_html(index=False,escape=True,float_format=lambda x:f"{x:.4f}") for name,df in report_tables(a).items())
    return """<!doctype html><html lang="en"><meta charset="utf-8"><title>Cost of Capital Analytics</title><style>body{font:15px system-ui;color:#172B3E;max-width:1100px;margin:40px auto;padding:20px}h2{color:#244D73}table{border-collapse:collapse;width:100%;font-size:12px}td,th{padding:8px;border-bottom:1px solid #dce3ea}th{background:#eef2f6}@media print{h2{break-after:avoid}tr{break-inside:avoid}}</style><h1>Cost of Capital Analytics | Research report</h1><p>Rates in decimals. User assumptions and dated research scenarios; not investment advice. Apple beta uses only five annual observations. BRICS scenarios hold financing assumptions constant.</p>"""+body+"</html>"
