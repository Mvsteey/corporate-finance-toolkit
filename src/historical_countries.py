"""Exact-date sovereign comparisons; no implicit fallback."""
from dataclasses import replace
from datetime import date
from src.cost_of_capital import calculate
from src.research_library import library

def options(rows):
    return {"dates": sorted({r["date"] for r in rows}, reverse=True),
            "countries": sorted({r["market"] for r in rows})}

def compare(a, as_of, countries, rows):
    date.fromisoformat(as_of)
    if not 1 <= len(countries) <= 50 or len(set(countries)) != len(countries):
        raise ValueError("Provide 1 to 50 distinct countries")
    lookup = {(r["market"], r["date"]): r for r in rows}
    baseline = calculate(replace(a, country_premium=0))
    result = []
    for country in countries:
        row = lookup.get((country, as_of))
        item = {"country": country, "source_date": as_of,
                "mature_erp": a.erp, "country_exposure": a.country_exposure,
                "country_premium": None, "source": None, "method": None,
                "cost_equity": None, "after_tax_debt": None, "wacc": None,
                "wacc_increment": None, "equity_risk_addon": None,
                "status": "Missing observation"}
        if row is not None:
            crp = row["value"]
            calculated = calculate(replace(a, country_premium=crp))
            item.update(calculated, country_premium=crp, source=row["source"],
                        method=row["method"], status="Imported; structural validation only",
                        equity_risk_addon=a.country_exposure*crp,
                        wacc_increment=calculated["wacc"]-baseline["wacc"])
        result.append(item)
    return result
