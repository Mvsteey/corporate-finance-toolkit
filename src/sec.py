"""Point-in-time annual US GAAP facts from SEC EDGAR."""
import json
from datetime import date
from urllib.request import Request, urlopen

def fetch_companyfacts(cik, user_agent):
    if not str(cik).isdigit() or len(str(cik)) > 10:
        raise ValueError("CIK must contain at most ten digits")
    if "@" not in user_agent or "\n" in user_agent or "\r" in user_agent:
        raise ValueError("Provide an identifying name and contact email")
    url=f"https://data.sec.gov/api/xbrl/companyfacts/CIK{int(cik):010d}.json"
    with urlopen(Request(url, headers={"User-Agent":user_agent,"Accept":"application/json"}),timeout=30) as response:
        return json.load(response)

def annual_fact(payload, tags, end, as_of, unit="USD", duration=True):
    """Select original or revised annual fact available by the cutoff."""
    end_date=date.fromisoformat(end)
    cutoff=date.fromisoformat(as_of)
    facts=payload["facts"]["us-gaap"]
    for tag in tags:
        rows=[]
        for row in facts.get(tag,{}).get("units",{}).get(unit,[]):
            if row.get("form") not in ("10-K","10-K/A") or row.get("end")!=end:
                continue
            if not row.get("filed") or date.fromisoformat(row["filed"])>cutoff:
                continue
            if duration:
                if not row.get("start") or not 330 <= (end_date-date.fromisoformat(row["start"])).days <= 380:
                    continue
            elif row.get("start"):
                continue
            rows.append(row)
        if rows:
            latest=max(r["filed"] for r in rows)
            selected=[r for r in rows if r["filed"]==latest]
            if len({r["val"] for r in selected})!=1:
                raise ValueError(f"Ambiguous {tag} facts")
            r=selected[0]
            return {"tag":tag,"value":r["val"]/1e6,"unit":unit+" millions","filed":r["filed"],"accession":r.get("accn"),"end":end}
    raise ValueError("Missing annual fact: "+", ".join(tags))

def operating_inputs(payload,end,as_of):
    mapping={"revenue":("RevenueFromContractWithCustomerExcludingAssessedTax","Revenues","SalesRevenueNet"),"ebit":("OperatingIncomeLoss",),"da":("DepreciationDepletionAndAmortization","DepreciationDepletionAndAmortizationPropertyPlantAndEquipment"),"capex":("PaymentsToAcquirePropertyPlantAndEquipment",)}
    return {k:annual_fact(payload,tags,end,as_of) for k,tags in mapping.items()}


# Standard consolidated US GAAP concepts; absent facts remain missing.
STATEMENT_TAGS = {
    "revenue": ("RevenueFromContractWithCustomerExcludingAssessedTax","Revenues","SalesRevenueNet"),
    "cost_of_revenue": ("CostOfRevenue","CostOfGoodsAndServicesSold"),
    "gross_profit": ("GrossProfit",),
    "ebit": ("OperatingIncomeLoss",),
    "net_income": ("NetIncomeLoss",),
    "tax_expense": ("IncomeTaxExpenseBenefit",),
    "pretax_income": ("IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",),
    "operating_cash_flow": ("NetCashProvidedByUsedInOperatingActivities",),
    "investing_cash_flow": ("NetCashProvidedByUsedInInvestingActivities",),
    "financing_cash_flow": ("NetCashProvidedByUsedInFinancingActivities",),
    "da": ("DepreciationDepletionAndAmortization","DepreciationDepletionAndAmortizationPropertyPlantAndEquipment"),
    "capex": ("PaymentsToAcquirePropertyPlantAndEquipment",),
    "dividends": ("PaymentsOfDividends","PaymentsOfDividendsCommonStock"),
    "buybacks": ("PaymentsForRepurchaseOfCommonStock",),
    "diluted_shares": ("WeightedAverageNumberOfDilutedSharesOutstanding",),
}
BALANCE_TAGS = {
    "assets": ("Assets",), "liabilities": ("Liabilities",),
    "equity": ("StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest","StockholdersEquity"),
    "current_assets": ("AssetsCurrent",), "current_liabilities": ("LiabilitiesCurrent",),
    "cash": ("CashAndCashEquivalentsAtCarryingValue",),
    "short_investments": ("ShortTermInvestments","MarketableSecuritiesCurrent"),
    "long_investments": ("LongTermInvestments","MarketableSecuritiesNoncurrent"),
    "receivables": ("AccountsReceivableNetCurrent",), "inventory": ("InventoryNet",),
    "payables": ("AccountsPayableCurrent",), "ppe": ("PropertyPlantAndEquipmentNet",),
    "commercial_paper": ("CommercialPaper",), "current_debt": ("LongTermDebtCurrent",),
    "noncurrent_debt": ("LongTermDebtNoncurrent",),
}

def statements(payload, end, as_of):
    result={}
    for duration,mapping in [(True,STATEMENT_TAGS),(False,BALANCE_TAGS)]:
        for key,tags in mapping.items():
            try:
                result[key]=annual_fact(payload,tags,end,as_of,unit="shares" if key=="diluted_shares" else "USD",duration=duration)
            except ValueError as exc:
                result[key]={"value":None,"issue":str(exc)}
    return result

def historical_statements(payload, as_of, years=5, end=None):
    date.fromisoformat(as_of)
    if end is not None:
        date.fromisoformat(end)
    if years < 1:
        raise ValueError('years must be positive')
    ends=set()
    for tag in STATEMENT_TAGS["revenue"]:
        for r in payload["facts"]["us-gaap"].get(tag,{}).get("units",{}).get("USD",[]):
            if r.get("form") in ("10-K","10-K/A") and r.get("start") and r.get("filed","9999")<=as_of and 330 <= (date.fromisoformat(r["end"])-date.fromisoformat(r["start"])).days <= 380:
                if end is None or r["end"] <= end:
                    ends.add(r["end"])
    selected=[]
    for end in sorted(ends,reverse=True):
        if not selected or (date.fromisoformat(selected[-1])-date.fromisoformat(end)).days>300:
            selected.append(end)
        if len(selected)>=years:
            break
    return {end:statements(payload,end,as_of) for end in reversed(selected)}
