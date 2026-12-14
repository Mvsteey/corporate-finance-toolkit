"""Editable Excel report with explicit snapshot provenance."""
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from dataclasses import asdict
from src.cost_of_capital import calculate

def integrated_excel(a, snapshots):
    calculate(a)
    wb=Workbook()
    ws=wb.active
    ws.title="Assumptions"
    ws.append(["Assumption","Editable value"])
    keys=["risk_free","beta","erp","debt_cost","tax","debt_weight","country_premium","country_exposure"]
    for k in keys:
        ws.append([k,getattr(a,k)])
        ws.cell(ws.max_row,2).font=Font(color="2563EB")
        ws.cell(ws.max_row,2).number_format="0.00" if k in ("beta","country_exposure") else "0.00%"
    summary=wb.create_sheet("Summary")
    summary.append(["Metric","Formula result"])
    summary.append(["Cost of equity","=Assumptions!B2+Assumptions!B3*Assumptions!B4+Assumptions!B8*Assumptions!B9"])
    summary.append(["After-tax cost of debt","=Assumptions!B5*(1-Assumptions!B6)"])
    summary.append(["WACC","=B2*(1-Assumptions!B7)+B3*Assumptions!B7"])
    for row in range(2,5): summary.cell(row,2).number_format="0.00%"
    sens=wb.create_sheet("Sensitivity")
    sens.append(["Beta / ERP",.03,.04,.05,.06,.07,.08])
    for cell in sens[1][1:]: cell.number_format="0.00%"
    for i,beta in enumerate([.6,.8,1,1.2,1.4,1.6,1.8,2],2):
        sens.cell(i,1,beta)
        for j in range(2,8):
            col=get_column_letter(j)
            cell=sens.cell(i,j,f"=(Assumptions!$B$2+$A{i}*{col}$1+Assumptions!$B$8*Assumptions!$B$9)*(1-Assumptions!$B$7)+Summary!$B$3*Assumptions!$B$7")
            cell.number_format="0.00%"
    notes=wb.create_sheet("Methodology")
    notes.append(["Scope","Notes"])
    notes.append(["Live formulas","Summary and sensitivity recalculate in Excel. Inputs are decimal rates except beta and exposure."])
    notes.append(["Snapshots","Research and comparison sheets are client-supplied snapshots, not independently verified or recalculated."])
    notes.append(["Sensitivity","Absolute beta and ERP grid; all other assumptions linked."])
    for name,rows in snapshots.items():
        if not rows: continue
        if len(rows)>10000: raise ValueError("Too many snapshot rows")
        sheet=wb.create_sheet(name)
        cols=list(dict.fromkeys(k for row in rows for k in row))
        if len(cols)>80: raise ValueError("Too many snapshot columns")
        def safe(v):
            if isinstance(v,(dict,list)): v=str(v)
            return v
        sheet.append(cols)
        for row in rows:
            sheet.append([safe(row.get(k)) for k in cols])
        # Prevent spreadsheet formula injection from imported text.
        for row in sheet.iter_rows():
            for cell in row:
                if isinstance(cell.value,str): cell.data_type="s"
    for sheet in wb:
        sheet.freeze_panes="A2"
        for cell in sheet[1]:
            cell.font=Font(color="FFFFFF",bold=True)
            cell.fill=PatternFill("solid",fgColor="0F172A")
        for col in sheet.columns:
            sheet.column_dimensions[col[0].column_letter].width=min(65,max(18,max(len(str(c.value or "")) if c.data_type!="f" else 18 for c in col)+2))
    out=BytesIO()
    wb.save(out)
    return out.getvalue()
