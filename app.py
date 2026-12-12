import io
import json
from pathlib import Path
from dataclasses import replace
import pandas as pd
import streamlit as st
from src.dcf import Assumptions, value
from src.sec import fetch_companyfacts, operating_inputs
from src.simulation import simulate

st.set_page_config(page_title="Corporate Valuation | DCF",layout="wide")
st.title("Corporate valuation")
st.caption("CF01 / Discounted cash flow / Annual FCFF model")
case=st.sidebar.selectbox("Dataset",["Synthetic company","Apple FY2024"])
filename="apple_fy2024.json" if case=="Apple FY2024" else "dcf_example.json"
uploaded=st.sidebar.file_uploader("Company assumptions (JSON)",type="json")
try:
    raw=json.load(uploaded) if uploaded else json.loads((Path(__file__).parent/("data/"+filename)).read_text())
    raw["growth"]=tuple(raw["growth"])
    a=Assumptions(**raw)
    st.sidebar.caption("Uploaded inputs — user supplied" if uploaded else case+" · USD millions, shares in millions")
    a=replace(a,margin=st.sidebar.number_input("EBIT margin (%)",value=a.margin*100)/100,terminal_growth=st.sidebar.number_input("Terminal growth (%)",value=a.terminal_growth*100)/100,erp=st.sidebar.number_input("Equity risk premium (%)",value=a.erp*100)/100)
    r=value(a)
except (ValueError,TypeError,KeyError,OverflowError) as e:
    st.error(str(e))
    st.stop()
cols=st.columns(4)
for c,label,v in zip(cols,["Enterprise value","Equity value","Value / share","WACC"],[f"{r['enterprise_value']:,.2f}",f"{r['equity_value']:,.2f}",f"{r['price']:,.2f}",f"{r['wacc']:.2%}"]):
    c.metric(label,v)
st.caption("Values in input currency units; share count must use matching scale.")
df=pd.DataFrame(r["forecast"])
st.subheader("Operating forecast")
st.line_chart(df.iloc[:-1].set_index("year")[["revenue","fcff"]])
st.dataframe(df.round(2),hide_index=True)
st.subheader("Sensitivity | ERP and terminal growth")
matrix={}
for dg in [-.01,-.005,0,.005,.01]:
    g=a.terminal_growth+dg
    column={}
    for de in [-.02,-.01,0,.01,.02]:
        e=a.erp+de
        try: column[f"{e:.2%}"]=value(replace(a,erp=e,terminal_growth=g))["price"]
        except ValueError: column[f"{e:.2%}"]=None
    matrix[f"{g:.2%}"]=column
sensitivity=pd.DataFrame(matrix)
st.dataframe(sensitivity.style.format("{:.2f}",na_rep="N/A"))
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
with st.expander("SEC EDGAR | annual operating facts"):
    with st.form("sec"):
        cik=st.text_input("CIK","320193")
        end=st.text_input("Fiscal period end","2024-09-28")
        cutoff=st.text_input("Filing cutoff","2024-11-01")
        agent=st.text_input("Identifying name and contact email")
        submit=st.form_submit_button("Retrieve facts")
    if submit:
        try:
            facts=operating_inputs(fetch_companyfacts(cik,agent),end,cutoff)
            st.dataframe(pd.DataFrame(facts).T)
            st.caption("Review and transfer to assumptions; no automatic balance sheet adjustments.")
        except (ValueError,KeyError,OSError) as exc:
            st.error(str(exc))
