from typing import Literal
from dataclasses import replace
import json
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from src.cost_of_capital import CapitalInputs, calculate, estimate_beta, rolling_beta, industry_beta, interest_cost, synthetic_spread, market_debt_weight, dcf_patch, unlever, relever
from src.capital_data import parse_returns, treasury_yields
from src.cf02_research import apple_beta, apple_returns, brics_comparison, country_catalog, global_comparison, debt_facts, historical_debt_costs, excel_report, html_report
from src.sec import fetch_companyfacts
from src.integrated_report import integrated_excel
from src.pdf_report import integrated_pdf
from src.market_series import market_series, historical_erp

app=FastAPI(title="Cost of Capital Analytics")
class Assumptions(BaseModel):
    risk_free:float=.04
    beta:float=1.4
    erp:float=.05
    debt_cost:float=.05
    tax:float=.2
    debt_weight:float=.2
    country_premium:float=0
    country_exposure:float=1
    def engine(self): return CapitalInputs(**self.model_dump())
def records(df): return json.loads(df.to_json(orient="records",date_format="iso"))
def guard(fn):
    try: return fn()
    except (ValueError,KeyError,TypeError) as e: raise HTTPException(422,str(e)) from e
    except OSError as e: raise HTTPException(502,"External data provider unavailable") from e
@app.post("/api/model")
def model(p:Assumptions):
    def run():
        a=p.engine()
        r=calculate(a)
        scenarios=[{"name":n,**calculate(replace(a,erp=max(0,a.erp+s),debt_cost=max(0,a.debt_cost+s)))} for n,s in [("Base",0),("Optimistic",-.01),("Pessimistic",.01)]]
        betas=[.6,.8,1,1.2,1.4,1.6,1.8,2]
        premiums=[.03,.04,.05,.06,.07,.08]
        return {**r,"equity_contribution":(1-a.debt_weight)*r["cost_equity"],"debt_contribution":a.debt_weight*r["after_tax_debt"],"scenarios":scenarios,"brics":records(brics_comparison(a)),"heatmap":{"betas":betas,"premiums":premiums,"values":[[calculate(replace(a,beta=b,erp=e))["wacc"] for e in premiums] for b in betas]}}
    return guard(run)
@app.get("/api/apple")
def apple(): return {"statistics":apple_beta(),"returns":records(apple_returns()),"note":"Five annual observations; exploratory only."}
class ScenarioRequest(BaseModel):
    base: Assumptions
    scenarios: dict[str, dict[str, float]]

@app.post("/api/scenarios")
def scenario_analysis(p: ScenarioRequest):
    def run():
        allowed = {"risk_free", "beta", "erp", "debt_cost", "tax", "debt_weight", "country_premium", "country_exposure"}
        if not p.scenarios or len(p.scenarios) > 6:
            raise ValueError("Provide between one and six named scenarios")
        output = []
        for name, changes in p.scenarios.items():
            if not name.strip() or len(name) > 40 or not changes or set(changes) - allowed:
                raise ValueError("Each scenario needs a name and valid assumption overrides")
            inputs = replace(p.base.engine(), **changes)
            result = calculate(inputs)
            output.append({"name": name, "inputs": {k: getattr(inputs, k) for k in allowed}, **result,
                           "equity_contribution": (1-inputs.debt_weight)*result["cost_equity"],
                           "debt_contribution": inputs.debt_weight*result["after_tax_debt"]})
        base = calculate(p.base.engine())["wacc"]
        for item in output:
            item["delta_wacc"] = item["wacc"] - base
        return {"base_wacc": base, "scenarios": output}
    return guard(run)

@app.get("/api/countries/catalog")
def catalog(): return country_catalog()

class CountryInput(BaseModel):
    country:str
    country_premium:float
    source:str
    as_of:str
class GlobalRequest(BaseModel):
    base:Assumptions
    countries:list[CountryInput]
@app.post("/api/countries")
def countries(p:GlobalRequest):
    def run():
        if not 1 <= len(p.countries) <= 50:
            raise ValueError("Provide 1 to 50 countries")
        return records(global_comparison(p.base.engine(),[c.model_dump() for c in p.countries]))
    return guard(run)

class CSV(BaseModel):
    csv:str
@app.get("/api/market-series/industry/{kind}")
def industry_series(kind: Literal["beta","asset_beta"]):
    from src.market_series import industry_benchmarks
    return industry_benchmarks(kind)

@app.get("/api/market-series/erp")
def erp_history(): return historical_erp()
@app.post("/api/market-series/{kind}")
def series(kind:str,p:CSV): return guard(lambda:market_series(p.csv,kind))
@app.post("/api/beta")
def beta(p:CSV):
    def run():
        if len(p.csv)>2_000_000: raise ValueError("CSV exceeds 2 MB")
        df=parse_returns(p.csv.encode())
        return {"statistics":estimate_beta(df),"returns":records(df)}
    return guard(run)
@app.post("/api/beta/rolling")
def beta_rolling(p:CSV, window:int=24):
    def run():
        if len(p.csv)>2_000_000: raise ValueError("CSV exceeds 2 MB")
        return records(rolling_beta(parse_returns(p.csv.encode()),window=window))
    return guard(run)
@app.get("/api/treasury/{year}")
def treasury(year:int): return guard(lambda:records(treasury_yields(year)))
class SEC(BaseModel):
    cik:str
    contact:str
    opening_end:str
    closing_end:str
    cutoff:str
class DebtHistory(BaseModel):
    cik:str
    contact:str
    as_of:str
    years:int=5
@app.post("/api/sec/debt-history")
def sec_debt_history(p:DebtHistory):
    def run():
        payload=fetch_companyfacts(p.cik,p.contact)
        return records(historical_debt_costs(payload,p.as_of,p.years))
    return guard(run)
@app.post("/api/sec")
def sec(p:SEC):
    def run():
        df,cost=debt_facts(fetch_companyfacts(p.cik,p.contact),p.opening_end,p.closing_end,p.cutoff)
        return {"facts":records(df),"cost":cost}
    return guard(run)
class Diagnostics(BaseModel):
    peers:list[dict[str,float]]
    target_de:float
    tax:float
    interest:float
    opening:float
    closing:float
    coverage:float
    debt:float
    equity:float
@app.post("/api/diagnostics")
def diagnostics(p:Diagnostics):
    def run():
        asset,levered=industry_beta(p.peers,p.target_de,p.tax)
        label,spread=synthetic_spread(p.coverage)
        return {"asset_beta":asset,"levered_beta":levered,"historical_debt_cost":interest_cost(p.interest,p.opening,p.closing),"credit_label":label,"illustrative_spread":spread,"market_debt_weight":market_debt_weight(p.debt,p.equity)}
    return guard(run)
class CRPOrigin(BaseModel):
    country: str
    as_of: str
    value: float

class IntegratedReport(BaseModel):
    crp_origin: CRPOrigin | None = None
    base:Assumptions
    scenario_overrides:dict[str,dict[str,float]]={}
    country_inputs:list[CountryInput]=[]
    debt_history:list[dict]=[]
    market_series:list[dict]=[]
    rolling_beta:list[dict]=[]

def report_snapshots(p:IntegratedReport):
    a=p.base.engine()
    scenarios=scenario_analysis(ScenarioRequest(base=p.base,scenarios=p.scenario_overrides))["scenarios"] if p.scenario_overrides else []
    countries_rows=countries(GlobalRequest(base=p.base,countries=p.country_inputs)) if p.country_inputs else []
    brics=records(brics_comparison(a))
    for row in brics:
        row["verification"]="Unverified legacy illustrative scenario; not a historical observation"
    provenance=[]
    if p.crp_origin is not None:
        from src.historical_countries import compare, library
        origin=p.crp_origin
        row=compare(a,origin.as_of,[origin.country],library("crp"))[0]
        if row["country_premium"] is None or abs(row["country_premium"]-a.country_premium)>1e-12 or abs(origin.value-a.country_premium)>1e-12:
            raise ValueError("Historical CRP attribution no longer matches the installed observation")
        provenance=[row]
    return {"Applied CRP source":provenance,"Custom scenarios":scenarios,"Country comparisons":countries_rows,"BRICS scenarios":brics,"Market research":p.market_series,"Rolling beta":p.rolling_beta,"Historical debt":p.debt_history}

@app.post("/api/report/pdf")
def report_pdf(p:IntegratedReport):
    return guard(lambda:Response(integrated_pdf(p.base.engine(),report_snapshots(p)),media_type="application/pdf",headers={"Content-Disposition":'attachment; filename="capital-research.pdf"'}))

@app.post("/api/report/xlsx")
def report_xlsx(p:IntegratedReport):
    return guard(lambda:Response(integrated_excel(p.base.engine(),report_snapshots(p)),media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"))

@app.post("/api/export/{kind}")
def export(kind:str,p:Assumptions):
    def run():
        a=p.engine()
        calculate(a)
        if kind=="xlsx": data,mime=excel_report(a),"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        elif kind=="html": data,mime=html_report(a),"text/html"
        elif kind=="json": data,mime=json.dumps(dcf_patch(a)),"application/json"
        else: raise HTTPException(404,"Unknown export")
        return Response(data,media_type=mime,headers={"Content-Disposition":f'attachment; filename="capital-research.{kind}"'})
    return guard(run)

class CoverageRequest(CSV):
    start_year:int
    end_year:int
    markets:list[str]

@app.post("/api/market-series/{kind}/coverage")
def series_coverage(kind:str,p:CoverageRequest):
    from src.market_series import coverage_report
    return guard(lambda:coverage_report(p.csv,kind,p.start_year,p.end_year,p.markets))

@app.get("/api/research-library/{kind}")
def research_library(kind:str):
    from src.research_library import library
    return guard(lambda:library(kind))

@app.get("/api/research-inventory")
def research_inventory():
    from src.research_inventory import inventory
    return inventory()


class HistoricalCountryRequest(BaseModel):
    base: Assumptions
    as_of: str
    countries: list[str]

@app.get("/api/countries/historical/options")
def historical_country_options():
    from src.historical_countries import options, library
    return guard(lambda: options(library("crp")))

@app.post("/api/countries/historical")
def historical_countries(p: HistoricalCountryRequest):
    from src.historical_countries import compare, library
    return guard(lambda: compare(p.base.engine(), p.as_of, p.countries, library("crp")))
