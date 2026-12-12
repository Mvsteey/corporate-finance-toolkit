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
