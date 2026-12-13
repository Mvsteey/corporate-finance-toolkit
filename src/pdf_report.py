"""Direct PDF research report; snapshot data is explicitly distinguished."""
from io import BytesIO
from dataclasses import asdict, replace
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from src.cost_of_capital import calculate

def integrated_pdf(a, snapshots):
    result=calculate(a)
    out=BytesIO()
    doc=SimpleDocTemplate(out,pagesize=A4,leftMargin=42,rightMargin=42,topMargin=48,bottomMargin=48)
    styles=getSampleStyleSheet()
    styles["Heading2"].textColor=colors.HexColor("#0F172A")
    story=[]
    def para(text,style="BodyText"):
        return Paragraph(escape(str(text)),styles[style])
    def heading(text):
        story.extend([Spacer(1,12),para(text,"Heading2")])
    def table(rows,widths):
        data=[[para(v,"BodyText") for v in row] for row in rows]
        tbl=Table(data,colWidths=widths,repeatRows=1,hAlign="LEFT")
        tbl.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#E2E8F0")),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F8FAFC")]),("VALIGN",(0,0),(-1,-1),"TOP"),("BOTTOMPADDING",(0,0),(-1,-1),6)]))
        story.append(tbl)
    story.extend([para("CF02 | Cost of capital","Title"),para("Financial research report"),Spacer(1,12)])
    heading("Executive summary")
    table([["Metric","Result"]]+[[k.replace("_"," ").title(),f"{v:.2%}"] for k,v in result.items()],[300,200])
    heading("Model assumptions")
    table([["Input","Value"]]+[[k.replace("_"," ").title(),f"{v:.3f}" if k in ("beta","country_exposure") else f"{v:.2%}"] for k,v in asdict(a).items()],[300,200])
    heading("WACC sensitivity")
    premiums=[.03,.04,.05,.06,.07,.08]
    table([["Beta / ERP"]+[f"{e:.0%}" for e in premiums]]+[[f"{b:.1f}"]+[f"{calculate(replace(a,beta=b,erp=e))['wacc']:.2%}" for e in premiums] for b in [.6,.8,1,1.2,1.4,1.6,1.8,2]],[80]+[70]*6)
    story.append(PageBreak())
    heading("Methodology and limitations")
    story.append(para("CAPM: risk-free rate + beta x ERP + country exposure x CRP. WACC weights equity and after-tax debt by market value. Sensitivity holds all other assumptions constant. Research snapshots below are client-supplied, may be stale and are not independently verified. Rates in snapshot tables are decimals unless noted. This is not investment advice."))
    rate_keys={"wacc","cost_equity","after_tax_debt","delta_wacc","country_premium","default_spread","mature_erp","published_total_erp","equity_risk_addon","wacc_increment","cost_of_debt","equity_contribution","debt_contribution"}
    def display(k,v):
        if v is None: return "Unavailable"
        if isinstance(v,(float,int)) and not isinstance(v,bool):
            return f"{v:.2%}" if k in rate_keys else f"{v:.4g}"
        return str(v)[:180]
    for name,rows in snapshots.items():
        if not rows: continue
        heading(name)
        story.append(para(f"{len(rows)} observations; PDF displays at most 50 per section. Full snapshots are available in Excel."))
        columns={"Custom scenarios":["name","cost_equity","after_tax_debt","wacc","delta_wacc"],"BRICS scenarios":["country","rating","country_premium","wacc","wacc_increment"],"Country comparisons":["country","country_premium","wacc","wacc_increment"]}.get(name)
        if columns:
            table([[k.replace("_"," ").title() for k in columns]]+[[display(k,row.get(k)) for k in columns] for row in rows[:50]],[500/len(columns)]*len(columns))
            if name=="BRICS scenarios":
                story.append(para("Source-labelled country estimates; full audit pending. Fixed January 2026 labelled vintage. Russia is unrated and has no published CDS estimate."))
            story.append(para("Full inputs and source fields are retained in the Excel export."))
            continue
        for row in rows[:50]:
            # Bound long user text and avoid oversized table cells.
            fields=[f"{k}: {display(k,v)}" for k,v in list(row.items())[:20]]
            story.append(para(" | ".join(fields)))
            story.append(Spacer(1,5))
    def footer(canvas,doc):
        canvas.setFont("Helvetica",9)
        canvas.setFillColor(colors.HexColor("#64748B"))
        canvas.drawString(42,25,"CF02  /  Research report")
        canvas.drawRightString(A4[0]-42,25,str(doc.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    return out.getvalue()
