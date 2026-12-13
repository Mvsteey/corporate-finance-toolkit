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

st.set_page_config(page_title="Cost of Capital Analytics",layout="wide",initial_sidebar_state="collapsed")
nav,theme=st.columns([5,1])
with nav:
    workspace=st.radio("Workspace",["Dashboard","Calculator","Scenarios","Reports"],horizontal=True,label_visibility="collapsed")
with theme:
    dark=st.toggle("Dark mode",value=False)
apply_style(dark)
masthead(workspace)
def pair(label,default,lo,hi,step,help):
    key="capital_"+label
    if key not in st.session_state:
        st.session_state[key]=float(default)
        st.session_state[key+"_slider"]=float(default)
    def sync(source,target):
        st.session_state[target]=st.session_state[source]
    l,r=st.columns([3,1])
    l.slider(label,float(lo),float(hi),step=float(step),key=key+"_slider",on_change=sync,args=(key+"_slider",key),help=help)
    r.number_input(label,min_value=float(lo),max_value=float(hi),step=float(step),key=key,on_change=sync,args=(key,key+"_slider"),label_visibility="collapsed")
    return st.session_state[key]
# Keep controls mounted across workspaces to preserve widget state.
inputs,visual=st.columns([1,1.35])
with inputs:
    with st.container(border=True):
        st.markdown("### Model assumptions")
        rf=pair("Risk-free rate (%)",4,-5,20,.25,"Currency-consistent default-free rate.")/100
        beta=pair("Levered beta",1.4,-2,5,.1,"Sensitivity to market returns.")
        erp=pair("Market risk premium (%)",5,0,20,.25,"Expected market excess return.")/100
        kd=pair("Pre-tax debt cost (%)",5,0,30,.25,"Marginal borrowing rate.")/100
        tax=pair("Tax rate (%)",20,0,60,1,"Usable marginal tax shield.")/100
        dw=pair("Debt weight (%)",20,0,95,1,"Debt divided by total market capital.")/100
        with st.expander("Advanced assumptions"):
            crp=pair("Country risk premium (%)",0,0,25,.25,"Incremental country risk.")/100
            exposure=pair("Country exposure",1,0,3,.1,"Exposure multiplier.")
a=CapitalInputs(rf,beta,erp,kd,tax,dw,crp,exposure)
r=calculate(a)
with visual:
    st.caption("LIVE MODEL · ILLUSTRATIVE ASSUMPTIONS")
    for cols,items in [(st.columns(2),[("WACC",r["wacc"],"Weighted equity and after-tax debt costs."),("Cost of equity",r["cost_equity"],"Risk-free rate + beta × ERP + country adjustment.")]),(st.columns(2),[("Cost of debt",kd,"Pre-tax marginal borrowing cost."),("Weighted debt contribution",dw*r["after_tax_debt"],"Debt weight × after-tax debt cost.")])]:
        for c,(label,value,help) in zip(cols,items):
            c.metric(label,f"{value:.2%}",help=help)
    with st.container(border=True):
        st.markdown("### Capital structure")
        f=go.Figure(go.Pie(labels=["Equity","Debt"],values=[1-dw,dw],hole=.78,marker=dict(colors=["#10B981","#64748B"]),textinfo="none"))
        f.add_annotation(text=f"{1-dw:.0%}<br>Equity",x=.5,y=.5,showarrow=False,font=dict(size=19))
        st.plotly_chart(chart(f),use_container_width=True)
        f=go.Figure(go.Bar(y=["WACC"],x=[100*(1-dw)*r["cost_equity"]],name="Equity contribution",orientation="h",marker_color="#10B981"))
        f.add_bar(y=["WACC"],x=[100*dw*r["after_tax_debt"]],name="Debt contribution",orientation="h",marker_color="#64748B")
        f.update_layout(barmode="relative")
        f.update_xaxes(title="Percentage points")
        st.plotly_chart(chart(f),use_container_width=True)
st.caption("Rates must share currency and nominal/real basis. No historical WACC series supplied; period deltas are not fabricated.")
if workspace in ("Dashboard","Calculator"):
    st.markdown("### Sensitivity | beta × market premium")
    betas=[.6,.8,1,1.2,1.4,1.6,1.8,2]
    premiums=[.03,.04,.05,.06,.07,.08]
    z=[[100*calculate(replace(a,beta=b,erp=p))["wacc"] for p in premiums] for b in betas]
    f=go.Figure(go.Heatmap(z=z,x=[f"{p:.0%}" for p in premiums],y=betas,colorscale=[[0,"#10B981"],[.5,"#F59E0B"],[1,"#EF4444"]],texttemplate="%{z:.2f}%"))
    f.update_xaxes(title="Market premium")
    f.update_yaxes(title="Beta")
    st.plotly_chart(chart(f),use_container_width=True)
if workspace=="Scenarios":
    st.markdown("### Scenario comparison")
    st.caption("Illustrative shocks: optimistic ERP and debt cost −1 pp; pessimistic +1 pp. Other inputs unchanged.")
    for c,(label,shock) in zip(st.columns(3),[("Base",0),("Optimistic",-.01),("Pessimistic",.01)]):
        s=calculate(replace(a,erp=max(0,erp+shock),debt_cost=max(0,kd+shock)))
        with c:
            with st.container(border=True):
                st.metric(label,f"{s['wacc']:.2%}",delta=f"{100*(s['wacc']-r['wacc']):+.2f} pp",delta_color="inverse")
                st.write(f"Equity {s['cost_equity']:.2%} · After-tax debt {s['after_tax_debt']:.2%}")
if workspace=="Reports":
    st.markdown("### Research exports")
    st.download_button("Excel workbook",excel_report(a),"capital-research.xlsx")
    st.download_button("Printable report (HTML)",html_report(a),"capital-research.html",mime="text/html")
    try:
        st.download_button("DCF assumptions patch",json.dumps(dcf_patch(a),indent=2),"capital-patch.json")
    except ValueError as exc:
        st.info(str(exc))
research=None
if workspace=="Calculator":
    research=st.selectbox("Research tools",["Beta estimation","Cost of equity","Cost of debt","Capital structure","Sensitivity"])
elif workspace=="Scenarios":
    research="Cost of equity"
if research == "Beta estimation":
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
            st.caption("Classical OLS confidence interval; manually transfer beta to calculator. No automatic market-data redistribution.")
        except (ValueError,KeyError) as exc:
            st.error(str(exc))
    st.subheader("Bottom-up beta")
    peers=st.data_editor(pd.DataFrame({"beta":[1.2,1.4],"de":[.3,.5],"tax":[.25,.25]}),num_rows="dynamic")
    try:
        u,l=industry_beta(peers.to_dict("records"),dw/(1-dw),tax)
        st.write(f"Mean asset beta: {u:.3f} | Target levered beta: {l:.3f}")
    except ValueError as exc:
        st.error(str(exc))
if research == "Cost of equity":
    st.subheader('BRICS | controlled USD scenarios')
    comparison=brics_comparison(a)
    st.dataframe(comparison.style.format({k:'{:.2%}' for k in comparison.select_dtypes(include='number').columns if k!='country_exposure'}),hide_index=True)
    st.plotly_chart(chart(go.Figure(go.Bar(x=comparison.country,y=100*comparison.wacc,marker_color='#10B981')),'WACC (%)'),use_container_width=True)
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
if research == "Cost of debt":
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
if research == "Capital structure":
    debt=st.number_input("Market debt value",min_value=0.,value=200.)
    equity=st.number_input("Market equity value",min_value=.01,value=800.)
    st.write(f"Market debt weight: {market_debt_weight(debt,equity):.2%}")
    st.write(f"Asset beta at target leverage: {unlever(beta,dw/(1-dw),tax):.3f}")
    st.caption("Debt weight in calculator is the target used in valuation.")
if research == "Sensitivity":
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
