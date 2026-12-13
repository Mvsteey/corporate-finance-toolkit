"""Cost of capital primitives. Rates are decimals; weights use market values."""
from dataclasses import dataclass, asdict
import math
import pandas as pd
from scipy.stats import linregress, t

def finite(*values):
    if not all(math.isfinite(v) for v in values):
        raise ValueError("Inputs must be finite")

def unlever(beta, debt_equity, tax):
    finite(beta, debt_equity, tax)
    if debt_equity < 0 or not 0 <= tax <= 1:
        raise ValueError("Invalid leverage or tax")
    return beta / (1 + (1-tax)*debt_equity)

def relever(beta, debt_equity, tax):
    unlever(beta, debt_equity, tax)
    return beta * (1 + (1-tax)*debt_equity)

def industry_beta(peers, target_de, tax):
    if not peers:
        raise ValueError("At least one peer required")
    asset = sum(unlever(p["beta"],p["de"],p["tax"]) for p in peers)/len(peers)
    return asset, relever(asset,target_de,tax)

def estimate_beta(returns, min_observations=12):
    """Paired simple returns, same frequency and currency; classical OLS inference."""
    x=returns[["market","stock"]].dropna()
    if len(x)<max(3,min_observations) or not x.map(math.isfinite).all().all() or x.market.nunique()<2 or x.stock.nunique()<2:
        raise ValueError("Insufficient finite paired returns with variation")
    r=linregress(x.market,x.stock)
    q=t.ppf(.975,len(x)-2)
    return dict(beta=r.slope,alpha=r.intercept,r_squared=r.rvalue**2,se=r.stderr,
                lower=r.slope-q*r.stderr,upper=r.slope+q*r.stderr,n=len(x))


def rolling_beta(returns, window=24, min_observations=12):
    """Trailing-window OLS beta, dated at each window's final return."""
    if not isinstance(window, int) or not isinstance(min_observations, int) or min_observations < 3 or window < min_observations:
        raise ValueError("Window must be >= minimum observations >= 3")
    x=returns[["date","market","stock"]].dropna().sort_values("date").reset_index(drop=True)
    if x.date.duplicated().any(): raise ValueError("Duplicate return dates")
    for key in ("market","stock"):
        x[key]=pd.to_numeric(x[key],errors="raise")
        if not x[key].map(math.isfinite).all() or (x[key]<-1).any():
            raise ValueError("Returns must be finite simple returns >= -100%")
    rows=[]
    for end in range(min_observations,len(x)+1):
        sample=x.iloc[max(0,end-window):end]
        if len(sample)>=min_observations:
            result=estimate_beta(sample,min_observations=min_observations)
            rows.append({"date":x.date.iloc[end-1].isoformat(),"beta":result["beta"],"r_squared":result["r_squared"],"observations":result["n"]})
    if not rows: raise ValueError("Not enough paired observations for rolling beta")
    return pd.DataFrame(rows)

def interest_cost(interest, opening_debt, closing_debt):
    finite(interest,opening_debt,closing_debt)
    if min(interest,opening_debt,closing_debt)<0 or opening_debt+closing_debt<=0:
        raise ValueError("Positive average debt and nonnegative interest required")
    return 2*interest/(opening_debt+closing_debt)

def synthetic_spread(coverage):
    """Illustrative scenario grid, not agency ratings or observed spreads."""
    finite(coverage)
    for floor,label,spread in [(8,"Strong",.01),(4,"Adequate",.02),(2,"Weak",.04),(1,"Stressed",.08)]:
        if coverage>=floor:
            return label,spread
    return "Distressed",.12

@dataclass(frozen=True)
class CapitalInputs:
    risk_free: float
    beta: float
    erp: float
    debt_cost: float
    tax: float
    debt_weight: float
    country_premium: float=0
    country_exposure: float=1

def calculate(a):
    finite(*asdict(a).values())
    if not 0<=a.tax<=1 or not 0<=a.debt_weight<1 or min(a.erp,a.debt_cost,a.country_premium,a.country_exposure)<0:
        raise ValueError("Invalid rates, tax or capital weights")
    adjusted_erp=a.erp
    equity=a.risk_free+a.beta*adjusted_erp+a.country_exposure*a.country_premium
    debt=a.debt_cost*(1-a.tax)
    return dict(cost_equity=equity,after_tax_debt=debt,wacc=(1-a.debt_weight)*equity+a.debt_weight*debt)

def market_debt_weight(debt,equity):
    finite(debt,equity)
    if debt<0 or equity<=0:
        raise ValueError("Positive equity and nonnegative debt required")
    return debt/(debt+equity)

def dcf_patch(a):
    # CF01 has no separate country premium; fold into risk-free input algebraically,
    # only if no country adjustment, otherwise reject to preserve interpretation.
    calculate(a)
    if a.country_premium*a.country_exposure:
        raise ValueError("CF01 does not support a separate country premium")
    return {k:getattr(a,k) for k in ("risk_free","beta","erp","debt_cost","tax","debt_weight")}
