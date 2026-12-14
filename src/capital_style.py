import streamlit as st
def apply_style(dark=False):
    st.session_state["capital_dark"]=dark
    bg,surface,border,fg,muted=("#0B1120","#0F172A","#334155","#F8FAFC","#94A3B8") if dark else ("#F8FAFC","#FFFFFF","#E2E8F0","#0F172A","#64748B")
    st.markdown(f"""<style>
    [data-testid="stAppViewContainer"],[data-testid="stHeader"]{{background:{bg};color:{fg};font-family:Inter,system-ui,sans-serif}}
    [data-testid="stMainBlockContainer"]{{max-width:1440px;padding-top:1.5rem}}
    [data-testid="stAppViewContainer"] h1,[data-testid="stAppViewContainer"] h2,[data-testid="stAppViewContainer"] h3,[data-testid="stMarkdownContainer"] p,[data-testid="stWidgetLabel"] p{{color:{fg}}}
    [data-testid="stCaptionContainer"] p{{color:{muted}}}
    [data-testid="stMetric"],[data-testid="stVerticalBlockBorderWrapper"]{{background:{surface};border:1px solid {border};border-radius:12px;padding:12px;box-shadow:0 1px 3px rgba(0,0,0,.06)}}
    [data-testid="stMetricValue"],[data-testid="stNumberInput"] input{{font-family:'JetBrains Mono','IBM Plex Mono',monospace;font-variant-numeric:tabular-nums;color:{fg}}}
    [data-testid="stMetricLabel"] p{{color:{muted}}}
    [data-testid="stNumberInput"] input,[data-testid="stTextInput"] input{{background:{surface};color:{fg}}}
    button{{transition:background .18s ease,border-color .18s ease}}
    .capital-hero{{background:linear-gradient(135deg,#0F172A,#1E3A5F);border-radius:14px;padding:24px 28px;margin:12px 0 24px;color:#F8FAFC;box-shadow:0 2px 12px rgba(16,185,129,.10)}}
    .capital-kicker{{color:#6EE7B7;font-size:11px;letter-spacing:.15em}}
    .capital-heading{{font-size:32px;font-weight:700;letter-spacing:-.04em}}
    .capital-sub{{color:#CBD5E1;font-size:14px}}
    </style>""",unsafe_allow_html=True)
def masthead(workspace):
    from html import escape
    st.markdown('<div class="capital-hero"><div class="capital-kicker">CAPITAL MARKETS / '+escape(workspace.upper())+'</div><div class="capital-heading">Cost of Capital Analytics</div><div class="capital-sub">Financing risk · Required returns · Capital structure</div></div>',unsafe_allow_html=True)
def chart(fig,unit=None):
    dark=st.session_state.get("capital_dark",False)
    bg,fg,grid=("#0F172A","#E2E8F0","#334155") if dark else ("#FFFFFF","#0F172A","#E2E8F0")
    fig.update_layout(template="plotly_dark" if dark else "plotly_white",paper_bgcolor=bg,plot_bgcolor=bg,font=dict(color=fg,family="Inter, Arial",size=12),height=300,margin=dict(l=25,r=25,t=35,b=45),legend=dict(orientation="h",y=1.12),colorway=["#10B981","#64748B","#F59E0B","#EF4444"])
    fig.update_xaxes(gridcolor=grid)
    fig.update_yaxes(gridcolor=grid)
    if unit: fig.update_yaxes(title=unit)
    return fig
