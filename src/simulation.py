"""Seeded conditional Monte Carlo valuation."""
from dataclasses import replace
from random import Random
from statistics import mean, median
from src.dcf import value

def simulate(a, draws=5000, seed=42, growth_sd=.02, margin_sd=.02, erp_sd=.01, terminal_sd=.005):
    if not 1 <= draws <= 100000 or min(growth_sd,margin_sd,erp_sd,terminal_sd)<0:
        raise ValueError("Invalid simulation parameters")
    value(a)
    rng=Random(seed)
    prices=[]
    drivers=[]
    for _ in range(draws):
        shock=rng.gauss(0,growth_sd)
        candidate=replace(a,growth=tuple(g+shock for g in a.growth),margin=rng.gauss(a.margin,margin_sd),erp=rng.gauss(a.erp,erp_sd),terminal_growth=rng.gauss(a.terminal_growth,terminal_sd))
        try:
            prices.append(value(candidate)["price"])
            drivers.append(dict(growth_shock=shock,margin=candidate.margin,erp=candidate.erp,terminal_growth=candidate.terminal_growth))
        except ValueError:
            continue
    if not prices:
        raise ValueError("No admissible simulations")
    ordered=sorted(prices)
    def quantile(p):
        i=p*(len(ordered)-1)
        lo=int(i)
        return ordered[lo]+(ordered[min(lo+1,len(ordered)-1)]-ordered[lo])*(i-lo)
    return dict(drivers=drivers,prices=prices,accepted=len(prices),rejected=draws-len(prices),mean=mean(prices),median=median(prices),p05=quantile(.05),p95=quantile(.95))
