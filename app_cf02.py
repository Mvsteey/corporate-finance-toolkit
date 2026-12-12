import json
from dataclasses import replace
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from src.cost_of_capital import *
from src.capital_data import treasury_yields,parse_returns
from src.capital_style import chart, apply_style, masthead
from src.cf02_research import apple_beta, apple_returns, brics_comparison, excel_report, html_report, debt_facts, APPLE_SOURCE, PREMIUM_SOURCE
from src.sec import fetch_companyfacts

st.set_page_config(page_title="Cost of Capital Analytics",layout="wide")
apply_style()
with st.sidebar:
    st.markdown("### Capital Analytics")
    workspace=st.radio("RESEARCH WORKSPACE",["Overview","Beta estimation","Cost of equity","Cost of debt","Capital structure","Sensitivity"])
    st.divider()
    st.caption("MODEL INPUTS · NOMINAL RATES")
masthead(workspace)
def rate(label,value):
    return st.sidebar.number_input(label,value=value,step=.25,format="%.2f")/100
rf=rate("Risk-free rate (%)",4.)
beta=st.sidebar.number_input("Levered beta",value=1.4,step=.1)
erp=rate("Mature-market ERP (%)",5.)
kd=rate("Pre-tax debt cost (%)",5.)
tax=st.sidebar.slider("Tax rate (%)",0,100,20)/100
dw=st.sidebar.slider("Debt weight (%)",0,95,20)/100
crp=rate("Country risk premium (%)",0.)
exposure=st.sidebar.number_input("Country exposure",min_value=0.,value=1.)
a=CapitalInputs(rf,beta,erp,kd,tax,dw,crp,exposure)
try:
    r=calculate(a)
except ValueError as exc:
    st.error(str(exc))
    st.stop()
for c,k,v in zip(st.columns([1.5,1,1,1]),["WACC","Cost of equity","After-tax debt","Levered beta"],[f"{r['wacc']:.2%}",f"{r['cost_equity']:.2%}",f"{r['after_tax_debt']:.2%}",f"{beta:.2f}"]):
    c.metric(k,v)
st.caption("Illustrative assumptions by default. All rates must share currency and nominal/real basis.")

if workspace == "Overview":
    st.markdown("### Funding profile")
    left,right=st.columns([1,1.4])
    with left:
        f=go.Figure(go.Pie(labels=["Equity","Debt"],values=[1-dw,dw],hole=.76,marker=dict(colors=["#39b9aa","#52647a"]),textinfo="none"))
        f.add_annotation(text=f"{1-dw:.0%}<br>Equity",x=.5,y=.5,showarrow=False,font=dict(size=19))
        st.plotly_chart(chart(f),use_container_width=True)
    with right:
        st.markdown("#### Discount rate composition")
        f=go.Figure(go.Bar(y=["Weighted cost"],x=[100*(1-dw)*r["cost_equity"]],name="Equity contribution",orientation="h",marker_color="#39b9aa"))
        f.add_bar(y=["Weighted cost"],x=[100*dw*r["after_tax_debt"]],name="Debt contribution",orientation="h",marker_color="#52647a")
        f.update_layout(barmode="stack")
        f.update_xaxes(title="Percentage points")
        st.plotly_chart(chart(f),use_container_width=True)
    st.markdown("### Research exports")
    st.download_button('Download research workbook',excel_report(a),'capital-research.xlsx',mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    st.download_button('Download printable report',html_report(a),'capital-research.html',mime='text/html')
    st.plotly_chart(chart(go.Figure(go.Bar(x=["Equity","After-tax debt","WACC"],y=[100*r[k] for k in ["cost_equity","after_tax_debt","wacc"]],marker_color=["#39b9aa","#52647a","#a7d8c8"])),"Percent"),use_container_width=True)
    try:
        st.download_button("Download DCF assumptions patch",json.dumps(dcf_patch(a),indent=2),"cf01-capital-patch.json")
        st.caption("Merge these fields into an existing DCF assumptions JSON; this is not a complete valuation input.")
    except ValueError as exc:
        st.info(str(exc))
if workspace == "Beta estimation":
    st.subheader('Apple | disclosed annual total returns')
    st.dataframe(pd.DataFrame([apple_beta()]),hide_index=True)
    st.dataframe(apple_returns(),hide_index=True)
    st.caption('Exploratory five-observation regression, rounded filing values; not a production beta. Source: '+APPLE_SOURCE)
    st.subheader("Historical beta | OLS")
    upload=st.file_uploader("Paired simple returns CSV (date, market, stock; decimal returns)",type="csv")
    if upload:
        try:
            df=parse_returns(upload.getvalue())
            b=estimate_beta(df)
            st.dataframe(pd.DataFrame([b]),hide_index=True)
            f=go.Figure(go.Scatter(x=df.market,y=df.stock,mode="markers",name="Returns"))
            x=[df.market.min(),df.market.max()]
            f.add_scatter(x=x,y=[b["alpha"]+b["beta"]*v for v in x],name="OLS fit")
            f.update_xaxes(title="Market return",tickformat=".1%")
            f.update_yaxes(tickformat=".1%")
            st.plotly_chart(chart(f,"Stock return"),use_container_width=True)
            st.caption("Classical OLS confidence interval; manually transfer beta to sidebar. No automatic market-data redistribution.")
        except (ValueError,KeyError) as exc:
            st.error(str(exc))
    st.subheader("Bottom-up beta")
    peers=st.data_editor(pd.DataFrame({"beta":[1.2,1.4],"de":[.3,.5],"tax":[.25,.25]}),num_rows="dynamic")
    try:
        u,l=industry_beta(peers.to_dict("records"),dw/(1-dw),tax)
        st.write(f"Mean asset beta: {u:.3f} | Target levered beta: {l:.3f}")
    except ValueError as exc:
        st.error(str(exc))
if workspace == "Cost of equity":
    st.subheader('BRICS | controlled USD scenarios')
    comparison=brics_comparison(a)
    st.dataframe(comparison.style.format({k:'{:.2%}' for k in comparison.columns if k!='country'}),hide_index=True)
    st.plotly_chart(chart(go.Figure(go.Bar(x=comparison.country,y=100*comparison.wacc,marker_color='#39b9aa')),'WACC (%)'),use_container_width=True)
    st.caption('January 2026 premium estimates; common user financing assumptions, mature ERP 4.23%. Russia unrated; estimate uncertain. '+PREMIUM_SOURCE)
    st.subheader("CAPM and country risk")
    st.write(f"Base CAPM: {rf+beta*erp:.2%} | Country adjustment: {crp*exposure:.2%}")
    st.caption("Use a currency-consistent default-free rate and avoid double counting sovereign risk. ERP and country premium are analyst inputs.")
    year=st.number_input("US Treasury observation year",1990,2100,2024)
    if st.button("Fetch official US Treasury yields"):
        try:
            st.session_state["treasury"]=treasury_yields(year)
        except Exception as exc:
            st.error(f"Treasury retrieval failed: {exc}")
    if "treasury" in st.session_state:
        st.dataframe(st.session_state["treasury"].tail(20),hide_index=True)
        st.caption("Source: US Treasury daily par yield curve, 10-year tenor; decimal yields. Select observation and transfer manually.")
if workspace == "Cost of debt":
    st.subheader('SEC financing facts | annual USD millions')
    cik=st.text_input('CIK',value='320193')
    contact=st.text_input('SEC identifying name and contact email',type='password')
    opening_end=st.text_input('Opening fiscal end',value='2023-09-30')
    closing_end=st.text_input('Closing fiscal end',value='2024-09-28')
    cutoff=st.text_input('Filing cutoff',value='2024-11-01')
    if st.button('Retrieve SEC financing facts'):
        try:
            facts,cost=debt_facts(fetch_companyfacts(cik,contact),opening_end,closing_end,cutoff)
            st.dataframe(facts,hide_index=True)
            st.write('Historical debt cost unavailable: incomplete facts' if cost is None else f'Historical debt cost: {cost:.2%}')
        except Exception as exc:
            st.error(str(exc))
    st.caption('Strict term debt and commercial paper mapping; missing facts are not zero. Other debt and lease categories require analyst review.')
    st.subheader("Debt cost diagnostics")
    interest=st.number_input("Annual interest expense",min_value=0.,value=50.)
    opening=st.number_input("Opening debt",min_value=0.,value=1000.)
    closing=st.number_input("Closing debt",min_value=0.,value=1000.)
    try:
        st.write(f"Historical interest / average debt: {interest_cost(interest,opening,closing):.2%}")
    except ValueError as exc:
        st.error(str(exc))
    coverage=st.number_input("EBIT / interest coverage",value=5.)
    label,spread=synthetic_spread(coverage)
    st.write(f"{label} | Illustrative spread: {spread:.2%} | Indicative debt cost: {rf+spread:.2%}")
    st.caption("Scenario grid, not agency ratings or observed market spreads. Historical interest cost is not marginal borrowing cost.")
if workspace == "Capital structure":
    debt=st.number_input("Market debt value",min_value=0.,value=200.)
    equity=st.number_input("Market equity value",min_value=.01,value=800.)
    st.write(f"Market debt weight: {market_debt_weight(debt,equity):.2%}")
    st.write(f"Asset beta at target leverage: {unlever(beta,dw/(1-dw),tax):.3f}")
    st.caption("Debt weight in sidebar is the target used in valuation.")
if workspace == "Sensitivity":
    st.subheader("WACC sensitivity | leverage and ERP")
    weights=[0,.1,.2,.3,.4,.5]
    premiums=[.03,.04,.05,.06,.07]
    asset=unlever(beta,dw/(1-dw),tax)
    z=[[100*calculate(replace(a,debt_weight=w,beta=relever(asset,w/(1-w),tax),erp=p))["wacc"] for p in premiums] for w in weights]
    f=go.Figure(go.Heatmap(z=z,x=[f"{p:.0%}" for p in premiums],y=[f"{w:.0%}" for w in weights],colorscale=[[0,"#17242f"],[.5,"#236b70"],[1,"#69cbb9"]],texttemplate="%{z:.2f}%"))
    f.update_xaxes(title="Equity risk premium")
    f.update_yaxes(title="Debt weight")
    st.plotly_chart(chart(f),use_container_width=True)
    st.caption("Relevered beta at each weight; debt cost held constant, so not an optimal capital structure model.")
