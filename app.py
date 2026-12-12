import io
import hashlib
import json
from pathlib import Path
from dataclasses import replace
import pandas as pd
import streamlit as st
from src.dcf import Assumptions, value
from src.sec import fetch_companyfacts, historical_statements
from src.analytics import sensitivity as sensitivity_grid, bridge, historical_metrics
import plotly.graph_objects as go
from src.simulation import simulate

st.set_page_config(page_title="Corporate Valuation | DCF",layout="wide")
st.title("Corporate valuation")
st.caption("CF01 / Discounted cash flow / Annual FCFF model")
case=st.sidebar.selectbox("Dataset",["Synthetic company","Apple FY2024"])
filename="apple_fy2024.json" if case=="Apple FY2024" else "dcf_example.json"
uploaded=st.sidebar.file_uploader("Company assumptions (JSON)",type="json")
try:
    input_key=hashlib.sha256(uploaded.getvalue()).hexdigest() if uploaded else case
    raw=json.loads(uploaded.getvalue()) if uploaded else json.loads((Path(__file__).parent/("data/"+filename)).read_text())
    raw["growth"]=tuple(raw["growth"])
    a=Assumptions(**raw)
    st.sidebar.caption("Uploaded inputs — user supplied" if uploaded else case+" · USD millions, shares in millions")
    a=replace(a,margin=st.sidebar.number_input("EBIT margin (%)",value=a.margin*100,key=input_key+"_margin")/100,terminal_growth=st.sidebar.number_input("Terminal growth (%)",value=a.terminal_growth*100,key=input_key+"_growth")/100,erp=st.sidebar.number_input("Equity risk premium (%)",value=a.erp*100,key=input_key+"_erp")/100)
    r=value(a)
except (ValueError,TypeError,KeyError,OverflowError) as e:
    st.error(str(e))
    st.stop()
cols=st.columns(4)
for c,label,v in zip(cols,["Enterprise value","Equity value","Value / share","WACC"],[f"{r['enterprise_value']:,.2f}",f"{r['equity_value']:,.2f}",f"{r['price']:,.2f}",f"{r['wacc']:.2%}"]):
    c.metric(label,v)
st.caption("Values in input currency units; share count must use matching scale.")
st.caption(f"Terminal value / enterprise value: {r['terminal_share']:.1%}" if r["terminal_share"] is not None else "Terminal value share undefined")
terminal=r["forecast"][-1]
reinvestment=terminal["capex"]-terminal["da"]+terminal["delta_nwc"]
if reinvestment>0 and terminal["nopat"]>0:
    implied_roic=a.terminal_growth*terminal["nopat"]/reinvestment
    st.caption(f"Implied terminal return on incremental capital: {implied_roic:.1%}. Review economic plausibility.")
df=pd.DataFrame(r["forecast"])
st.subheader("Operating forecast")
st.line_chart(df.iloc[:-1].set_index("year")[["revenue","fcff"]])
st.dataframe(df.round(2),hide_index=True)
st.subheader("Sensitivity | WACC and terminal growth")
rates=[r["wacc"]+d for d in [-.02,-.01,0,.01,.02]]
growth_rates=[a.terminal_growth+d for d in [-.01,-.005,0,.005,.01]]
sensitivity=pd.DataFrame(sensitivity_grid(a,rates,growth_rates),index=[f"{x:.2%}" for x in rates],columns=[f"{x:.2%}" for x in growth_rates])
st.plotly_chart(go.Figure(go.Heatmap(z=sensitivity.values,x=list(sensitivity.columns),y=list(sensitivity.index),colorscale="Blues",text=sensitivity.round(2).values,texttemplate="%{text}",colorbar=dict(title="Value/share"))).update_layout(xaxis_title="Terminal growth",yaxis_title="WACC"),use_container_width=True)
st.subheader("Enterprise-to-equity bridge")
st.plotly_chart(go.Figure(go.Waterfall(x=["Forecast PV","Terminal PV","Debt","Excess cash","Equity value"],measure=["relative","relative","relative","relative","total"],y=bridge(a)[:-1]+[0],increasing=dict(marker=dict(color="#244D73")),decreasing=dict(marker=dict(color="#A65B52")),totals=dict(marker=dict(color="#172B3E")))),use_container_width=True)
if case=="Apple FY2024" and not uploaded:
    st.subheader("Historical operating performance")
    history=pd.read_csv(Path(__file__).parent/"data/apple_history.csv").to_dict("records")
    hist=pd.DataFrame(historical_metrics(history))
    st.line_chart(hist.set_index("end")[["revenue","ebit","operating_cash_flow"]])
    st.dataframe(hist.round(4),hide_index=True)
st.subheader("Scenarios")
scenarios=[]
for name,shift in [("Downside",-.02),("Base",0),("Upside",.02)]:
    try: scenarios.append({"scenario":name,"value_per_share":value(replace(a,growth=tuple(g+shift for g in a.growth),margin=a.margin+shift))["price"]})
    except ValueError: scenarios.append({"scenario":name,"value_per_share":None})
st.dataframe(pd.DataFrame(scenarios),hide_index=True)
buf=io.BytesIO()
with pd.ExcelWriter(buf,engine="openpyxl") as writer:
    df.to_excel(writer,sheet_name="Forecast",index=False)
    sensitivity.to_excel(writer,sheet_name="Sensitivity")
    pd.DataFrame([{k:v for k,v in r.items() if k!="forecast"}]).to_excel(writer,sheet_name="Valuation",index=False)
    pd.DataFrame([vars(a)]).to_excel(writer,sheet_name="Assumptions",index=False)
    pd.DataFrame(scenarios).to_excel(writer,sheet_name="Scenarios",index=False)
st.download_button("Export valuation workbook",buf.getvalue(),"valuation.xlsx")

st.divider()
st.subheader("Valuation uncertainty")
draws=st.slider("Simulation draws",1000,10000,5000,1000)
if st.button("Run simulation"):
    mc=simulate(a,draws)
    c=st.columns(3)
    for col,k in zip(c,["p05","median","p95"]):
        col.metric(k.upper(),f"{mc[k]:,.2f}")
    st.caption(f"Accepted {mc['accepted']:,}; rejected {mc['rejected']:,}. Illustrative conditional distribution.")
    import numpy as np
    counts,edges=np.histogram(mc["prices"],bins=40)
    st.bar_chart(pd.DataFrame({"value":(edges[:-1]+edges[1:])/2,"frequency":counts}).set_index("value"))
    driver_frame=pd.DataFrame(mc["drivers"]).assign(value=mc["prices"])
    st.caption("Spearman rank correlations with value; conditional on accepted draws, not causal effects.")
    st.bar_chart(driver_frame.corr(method="spearman")["value"].drop("value"))
with st.expander("SEC EDGAR | annual financial statements"):
    with st.form("sec"):
        cik=st.text_input("CIK","320193")
        end=st.text_input("Fiscal period end","2024-09-28")
        cutoff=st.text_input("Filing cutoff","2024-11-01")
        agent=st.text_input("Identifying name and contact email")
        submit=st.form_submit_button("Retrieve facts")
    if submit:
        try:
            history=historical_statements(fetch_companyfacts(cik,agent),cutoff,end=end)
            if not history:
                raise ValueError("No annual statements for selected period")
            st.dataframe(pd.DataFrame([dict(end=k,**{n:f["value"] for n,f in v.items()}) for k,v in history.items()]))
            st.dataframe(pd.DataFrame(history[max(history)]).T)
            st.download_button("Download source facts",json.dumps(history,indent=2),"sec_facts.json")
            st.caption("Review and transfer to assumptions; no automatic balance sheet adjustments.")
        except (ValueError,KeyError,OSError) as exc:
            st.error(str(exc))
