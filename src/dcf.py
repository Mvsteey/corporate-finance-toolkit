"""Annual, end-of-period FCFF and FCFE discounted cash flow models."""
from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class Assumptions:
    revenue: float
    growth: tuple[float, ...]
    margin: float
    tax: float
    da: float
    capex: float
    nwc: float
    risk_free: float
    beta: float
    erp: float
    debt_cost: float
    debt_weight: float
    terminal_growth: float
    debt: float
    cash: float
    shares: float

    def validate(self):
        values = [v for k,v in vars(self).items() if k != "growth"] + list(self.growth)
        if not all(isfinite(v) for v in values):
            raise ValueError("Inputs must be finite")
        if not self.growth or any(g <= -1 for g in self.growth):
            raise ValueError("Forecast growth must exceed -100%")
        if self.revenue <= 0 or self.shares <= 0 or min(self.debt,self.cash,self.da,self.capex,self.nwc,self.beta,self.erp,self.debt_cost) < 0:
            raise ValueError("Invalid balance sheet or operating inputs")
        if not 0 <= self.tax <= 1 or not 0 <= self.debt_weight < 1:
            raise ValueError("Invalid tax or debt weight")
        if self.terminal_growth <= -1:
            raise ValueError("Terminal growth must exceed -100%")

def cost_of_equity(a):
    return a.risk_free + a.beta * a.erp

def wacc(a):
    return (1-a.debt_weight)*cost_of_equity(a) + a.debt_weight*a.debt_cost*(1-a.tax)

def present_value(flows, rate, growth, terminal_flow):
    if not all(isfinite(x) for x in [rate,growth,terminal_flow,*flows]) or rate <= max(growth,0) or not flows:
        raise ValueError("Positive discount rate must exceed terminal growth")
    if terminal_flow <= 0:
        raise ValueError("Gordon growth requires positive terminal cash flow")
    pv = sum(f/(1+rate)**t for t,f in enumerate(flows,1))
    tv = terminal_flow/(rate-growth)
    return pv, tv/(1+rate)**len(flows)

def forecast(a):
    a.validate()
    rows=[]
    previous=a.revenue
    for t,g in enumerate((*a.growth,a.terminal_growth),1):
        revenue=previous*(1+g)
        ebit=revenue*a.margin
        da=revenue*a.da
        capex=revenue*a.capex
        delta_nwc=(revenue-previous)*a.nwc
        fcff=ebit*(1-a.tax)+da-capex-delta_nwc
        rows.append(dict(year=t,revenue=revenue,ebit=ebit,nopat=ebit*(1-a.tax),da=da,capex=capex,delta_nwc=delta_nwc,fcff=fcff))
        previous=revenue
    return rows

def value(a):
    rows=forecast(a)
    rate=wacc(a)
    pv,pvt=present_value([r["fcff"] for r in rows[:-1]],rate,a.terminal_growth,rows[-1]["fcff"])
    ev=pv+pvt
    equity=ev-a.debt+a.cash
    return dict(wacc=rate,cost_of_equity=cost_of_equity(a),pv_forecast=pv,pv_terminal=pvt,enterprise_value=ev,equity_value=equity,price=equity/a.shares,terminal_share=pvt/ev if ev else None,forecast=rows)

def value_fcfe(flows, terminal_flow, equity_rate, growth, shares, excess_cash=0):
    """FCFE inputs must already include net borrowing and after-tax interest."""
    if shares <= 0 or excess_cash < 0 or not isfinite(shares) or not isfinite(excess_cash):
        raise ValueError("Invalid shares or excess cash")
    pv,pvt=present_value(list(flows),equity_rate,growth,terminal_flow)
    return (pv+pvt+excess_cash)/shares
