"""Presentation layer scoped to the capital analytics application."""
import streamlit as st

def apply_style():
    st.markdown("""<style>
    :root {color-scheme:dark}
    [data-testid="stAppViewContainer"], [data-testid="stHeader"] {background:#101820;color:#e6edf3}
    [data-testid="stSidebar"] {background:#17232e;border-right:1px solid #293946}
    [data-testid="stSidebar"] * {color:#d8e4ed}
    [data-testid="stMainBlockContainer"] {max-width:1500px;padding-top:2rem}
    [data-testid="stAppViewContainer"] h1,[data-testid="stAppViewContainer"] h2,[data-testid="stAppViewContainer"] h3,[data-testid="stAppViewContainer"] h4 {color:#e6edf3;letter-spacing:-.025em}
    [data-testid="stMetric"] {background:#17232e;border:1px solid #2b3c49;border-radius:8px;padding:18px 20px;min-height:112px}
    [data-testid="stMetricValue"] {color:#74d7c6;font-variant-numeric:tabular-nums}
    [data-testid="stMetricLabel"] p,[data-testid="stCaptionContainer"] p {color:#aabdc9}
    [data-testid="stWidgetLabel"] p {color:#cbd9e2}
    [data-testid="stMarkdownContainer"] p {color:#d2dee6}
    [data-testid="stSidebar"] [role="radiogroup"] {gap:8px}
    [data-testid="stSidebar"] [role="radiogroup"] label {padding:7px 8px;border-radius:5px}
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:#25434a}
    [data-testid="stNumberInput"] input,[data-testid="stTextInput"] input {background:#20313e;color:#edf4f8}
    [data-testid="stButton"] button,[data-testid="stDownloadButton"] button {background:#20313e;color:#e6edf3;border:1px solid #3c5965;border-radius:6px}
    [data-testid="stButton"] button:hover,[data-testid="stDownloadButton"] button:hover {border-color:#74d7c6;color:#74d7c6}
    [data-testid="stFileUploaderDropzone"] {background:#20313e;color:#e6edf3}
    .capital-kicker {font-size:11px;letter-spacing:.18em;color:#74d7c6;font-weight:600;margin-bottom:8px}
    .capital-heading {font-size:36px;font-weight:650;letter-spacing:-.04em;color:#e6edf3;margin:0}
    .capital-sub {color:#aabdc9;font-size:14px;margin:6px 0 24px}
    </style>""",unsafe_allow_html=True)

def masthead(workspace):
    from html import escape
    st.markdown('<div class="capital-kicker">CAPITAL MARKETS / '+escape(workspace.upper())+'</div><div class="capital-heading">Cost of Capital Analytics</div><div class="capital-sub">Financing risk · Required returns · Capital structure research</div>',unsafe_allow_html=True)

def chart(fig,unit=None):
    fig.update_layout(template="plotly_dark",paper_bgcolor="#101820",plot_bgcolor="#17232e",font=dict(color="#cbd9e2",size=12),height=310,margin=dict(l=20,r=20,t=35,b=40),legend=dict(orientation="h",y=1.12),colorway=["#39b9aa","#91a8c0","#d0a76b"])
    fig.update_xaxes(gridcolor="#293946",zerolinecolor="#52647a")
    fig.update_yaxes(gridcolor="#293946",zerolinecolor="#52647a")
    if unit:
        fig.update_yaxes(title=unit)
    return fig
