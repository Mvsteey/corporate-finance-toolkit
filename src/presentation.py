"""Display-only helpers; valuation calculations remain in src.dcf."""
from html import escape
import plotly.graph_objects as go

def money(value, apple):
    if not apple:
        return f"{value:,.2f}"
    if abs(value)>=1_000_000:
        return f"${value/1_000_000:,.3f}T"
    if abs(value)>=1000:
        return f"${value/1000:,.2f}B"
    return f"${value:,.2f}M"

def chart(fig, unit=None):
    fig.update_layout(template="plotly_white",height=340,autosize=True,margin=dict(l=20,r=20,t=35,b=45),font=dict(color="#172B3E",size=12),legend=dict(orientation="h",y=1.12),hoverlabel=dict(namelength=-1))
    if unit:
        fig.update_yaxes(title=unit)
    return fig

def report_html(label,a,r,df,sensitivity,scenarios,apple):
    import pandas as pd
    metrics=pd.DataFrame({"Measure":["Enterprise value","Equity value","Value per share","WACC"],"Value":[money(r["enterprise_value"],apple),money(r["equity_value"],apple),f"{r['price']:,.2f}",f"{r['wacc']:.2%}"]})
    sections=[("Valuation summary",metrics),("Assumptions (rates as decimals)",pd.DataFrame([{"Input":k,"Value":str(v)} for k,v in vars(a).items()])),("Forecast (last row is terminal)",df),("Sensitivity",sensitivity),("Scenarios",pd.DataFrame(scenarios))]
    body="".join(f"<h2>{escape(title)}</h2>"+table.to_html(index=title=="Sensitivity",escape=True,float_format=lambda x:f"{x:,.2f}") for title,table in sections)
    units="USD millions; shares in millions." if apple else "User input units; consistent monetary and share scales required."
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>CF01 valuation report</title><style>body{{font:15px system-ui;color:#172B3E;max-width:1000px;margin:40px auto;padding:0 20px}}h1,h2{{color:#244D73}}table{{border-collapse:collapse;width:100%;font-size:12px}}td,th{{padding:7px;border-bottom:1px solid #dce3ea;text-align:right}}th{{background:#eef2f6}}@media print{{body{{margin:0}}h2{{break-after:avoid}}tr{{break-inside:avoid}}}}</style><h1>CF01 | {escape(label)}</h1><p>{units} Illustrative research valuation; not investment advice.</p>{body}<h2>Limitations</h2><p>Constant operating ratios, target financing weights and illustrative terminal assumptions. Apple case uses FY2024 filing information available 1 November 2024. See repository methodology for source and model limitations.</p></html>"""
