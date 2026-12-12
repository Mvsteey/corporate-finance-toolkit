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
st.title("Corporate valuation | CF01")
st.caption("Corporate Finance Toolkit / Research & valuation / Annual FCFF")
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

from src.presentation import chart, report_html, money
label = "Uploaded company" if uploaded else case
apple = case == "Apple FY2024" and not uploaded
scale = 1000 if apple else 1
unit = "USD billions" if apple else "Input monetary units"
prefix = "$" if apple else ""
st.subheader(label)
cols=st.columns(4)
for c,k,v in zip(cols,["Enterprise value","Equity value","Value / share","WACC"],[money(r["enterprise_value"],apple),money(r["equity_value"],apple),f"{prefix}{r['price']:,.2f}",f"{r['wacc']:.2%}"]):
    c.metric(k,v)
st.caption("Historical research case; illustrative assumptions, not a price target." if apple else "Monetary inputs and shares must use consistent scales.")
df=pd.DataFrame(r["forecast"])
rates=[r["wacc"]+d for d in [-.02,-.01,0,.01,.02]]
growth_rates=[a.terminal_growth+d for d in [-.01,-.005,0,.005,.01]]
sensitivity=pd.DataFrame(sensitivity_grid(a,rates,growth_rates),index=[f"{x:.2%}" for x in rates],columns=[f"{x:.2%}" for x in growth_rates])
scenarios=[]
for name,shift in [("Downside",-.02),("Base",0),("Upside",.02)]:
    try: scenarios.append({"scenario":name,"value_per_share":value(replace(a,growth=tuple(g+shift for g in a.growth),margin=a.margin+shift))["price"]})
    except ValueError: scenarios.append({"scenario":name,"value_per_share":None})
overview,financials,valuation,risk,sources=st.tabs(["Overview","Financials","Valuation","Risk analysis","Data sources"])
with overview:
    st.subheader("Free cash flow forecast")
    st.plotly_chart(chart(go.Figure(go.Bar(x=[f"Y{x}" for x in df.year[:-1]],y=df.fcff[:-1]/scale,marker_color="#244D73")),unit),use_container_width=True)
    st.subheader("Scenario valuation")
    st.plotly_chart(chart(go.Figure(go.Bar(x=[s["scenario"] for s in scenarios],y=[s["value_per_share"] for s in scenarios],marker_color=["#A65B52","#244D73","#528475"])), "Value per share"),use_container_width=True)
    st.caption(f"Terminal value / enterprise value: {r['terminal_share']:.1%}" if r["terminal_share"] is not None else "Terminal value share undefined")
    terminal=r["forecast"][-1]
    reinvestment=terminal["capex"]-terminal["da"]+terminal["delta_nwc"]
    if reinvestment>0 and terminal["nopat"]>0:
        st.caption(f"Implied terminal return on incremental capital: {a.terminal_growth*terminal['nopat']/reinvestment:.1%}. Review economic plausibility.")
with financials:
    st.subheader("Operating forecast")
    f=go.Figure()
    for k,n,c in [("revenue","Revenue","#244D73"),("fcff","Free cash flow","#528475")]:
        f.add_scatter(x=df.year[:-1],y=df[k][:-1]/scale,name=n,mode="lines+markers",line=dict(color=c))
    st.plotly_chart(chart(f,unit),use_container_width=True)
    display=df.copy()
    display["year"]=[f"Year {x}" for x in df.year[:-1]]+["Terminal"]
    display.iloc[:,1:]=display.iloc[:,1:]/scale
    display.columns=["Period","Revenue","EBIT","NOPAT","D&A","CAPEX","Change in NWC","FCFF"]
    st.caption(unit)
    st.dataframe(display.style.format(precision=2,thousands=","),hide_index=True,use_container_width=True)
    if apple:
        st.subheader("Historical operating performance")
        hist=pd.DataFrame(historical_metrics(pd.read_csv(Path(__file__).parent/"data/apple_history.csv").to_dict("records")))
        f=go.Figure()
        for k,n,c in [("revenue","Revenue","#244D73"),("ebit","EBIT","#528475"),("operating_cash_flow","Operating cash flow","#91A7BE")]:
            f.add_scatter(x=hist.end.str[:4],y=hist[k]/scale,name=n,mode="lines+markers",line=dict(color=c))
        st.plotly_chart(chart(f,unit),use_container_width=True)
        h=hist.rename(columns=lambda k:k.replace("_"," ").title())
        ratios=[k for k in h if k.endswith("Margin") or k.endswith("Ratio") or k=="Revenue Growth"]
        st.caption("Historical statement amounts in USD millions")
        st.dataframe(h.style.format({k:"{:.2%}" for k in ratios},precision=2,thousands=",",na_rep="—"),hide_index=True,use_container_width=True)
with valuation:
    st.subheader("Valuation assumptions")
    assumptions=pd.DataFrame({"Assumption":list(vars(a)),"Value":[str(v) if isinstance(v,(tuple,list)) else f"{v:.2%}" if k in {"margin","tax","da","capex","nwc","risk_free","erp","debt_cost","debt_weight","terminal_growth"} else f"{v:,.4g}" for k,v in vars(a).items()]})
    assumptions["Assumption"]=assumptions["Assumption"].str.replace("_"," ").str.title()
    st.dataframe(assumptions,hide_index=True,use_container_width=True)
    st.subheader("WACC and terminal growth sensitivity")
    f=go.Figure(go.Heatmap(z=sensitivity.values,x=list(sensitivity.columns),y=list(sensitivity.index),colorscale="Blues",text=sensitivity.round(2).values,texttemplate="%{text}",colorbar=dict(title="Value/share")))
    f.update_xaxes(title="Terminal growth",type="category")
    f.update_yaxes(title="WACC",type="category",autorange="reversed")
    st.plotly_chart(chart(f),use_container_width=True)
    st.subheader("Enterprise-to-equity bridge")
    f=go.Figure(go.Waterfall(x=["Forecast PV","Terminal PV","Debt","Excess cash","Equity value"],measure=["relative","relative","relative","relative","total"],y=[v/scale for v in bridge(a)[:-1]]+[0],increasing=dict(marker=dict(color="#244D73")),decreasing=dict(marker=dict(color="#A65B52")),totals=dict(marker=dict(color="#172B3E"))))
    st.plotly_chart(chart(f,unit),use_container_width=True)
    buf=io.BytesIO()
    with pd.ExcelWriter(buf,engine="openpyxl") as writer:
        df.to_excel(writer,sheet_name="Forecast",index=False)
        sensitivity.to_excel(writer,sheet_name="Sensitivity")
        pd.DataFrame([{k:v for k,v in r.items() if k!="forecast"}]).to_excel(writer,sheet_name="Valuation",index=False)
        pd.DataFrame([vars(a)]).to_excel(writer,sheet_name="Assumptions",index=False)
        pd.DataFrame(scenarios).to_excel(writer,sheet_name="Scenarios",index=False)
    st.download_button("Export valuation workbook",buf.getvalue(),"valuation.xlsx")
    st.download_button("Download valuation report (HTML)",report_html(label,a,r,df,sensitivity,scenarios,apple),"valuation-report.html",mime="text/html")
with risk:
    st.subheader("Valuation uncertainty")
    draws=st.slider("Simulation draws",1000,10000,5000,1000)
    sim_key=(repr(a),draws)
    if st.button("Run simulation"):
        try:
            st.session_state["simulation_result"]=(sim_key,simulate(a,draws))
        except ValueError as exc:
            st.error(str(exc))
    saved=st.session_state.get("simulation_result")
    if saved and saved[0]==sim_key:
        mc=saved[1]
        for col,k in zip(st.columns(3),["p05","median","p95"]):
            col.metric(k.upper(),f"{mc[k]:,.2f}")
        st.caption(f"Accepted {mc['accepted']:,}; rejected {mc['rejected']:,}. Illustrative conditional distribution.")
        f=go.Figure(go.Histogram(x=mc["prices"],nbinsx=40,marker_color="#244D73"))
        for k in ["p05","median","p95"]:
            f.add_vline(x=mc[k],line_dash="dash",line_color="#A65B52",annotation_text=k.upper())
        f.update_xaxes(title="Value per share",tickformat=".0f")
        st.plotly_chart(chart(f,"Frequency"),use_container_width=True)
        d=pd.DataFrame(mc["drivers"]).assign(value=mc["prices"]).corr(method="spearman")["value"].drop("value").sort_values()
        names={"growth_shock":"Revenue growth shock","margin":"EBIT margin","erp":"Equity risk premium","terminal_growth":"Terminal growth"}
        f=go.Figure(go.Bar(y=[names[k] for k in d.index],x=d.values,orientation="h",marker_color=["#A65B52" if v<0 else "#244D73" for v in d]))
        f.update_xaxes(title="Spearman correlation",range=[-1,1])
        st.plotly_chart(chart(f),use_container_width=True)
        st.caption("Conditional on accepted draws; correlations are not causal effects.")
with sources:
    st.subheader("Data provenance")
    st.markdown("[Apple FY2024 Form 10-K](https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240928.htm) · [FY2023 Form 10-K](https://www.sec.gov/Archives/edgar/data/320193/000032019323000106/aapl-20230930.htm)")
    st.caption("Apple filing cutoff: 1 November 2024. Uploaded and synthetic inputs are not SEC-verified.")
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
    
