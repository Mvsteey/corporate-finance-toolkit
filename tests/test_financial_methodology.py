import unittest
import pandas as pd
from src.cost_of_capital import CapitalInputs,calculate,unlever,relever,industry_beta,interest_cost,market_debt_weight,estimate_beta,dcf_patch

class FinancialMethodologyTests(unittest.TestCase):
    def test_country_adjusted_wacc(self):
        a=CapitalInputs(.04,1.2,.05,.06,.25,.3,.03,.5)
        r=calculate(a)
        self.assertAlmostEqual(r["cost_equity"],.115)
        self.assertAlmostEqual(r["after_tax_debt"],.045)
        self.assertAlmostEqual(r["wacc"],.094)
        with self.assertRaises(ValueError): dcf_patch(a)
    def test_leverage(self):
        self.assertAlmostEqual(unlever(1.4,.5,.2),1)
        self.assertAlmostEqual(relever(1,.75,.2),1.6)
        asset,equity=industry_beta([dict(beta=1.4,de=.5,tax=.2),dict(beta=1.2,de=.25,tax=.2)],.75,.2)
        self.assertAlmostEqual(asset,1)
        self.assertAlmostEqual(equity,1.6)
        self.assertAlmostEqual(market_debt_weight(30,70),.3)
    def test_debt(self):
        self.assertAlmostEqual(interest_cost(6,80,120),.06)
        with self.assertRaises(ValueError): interest_cost(6,0,0)
    def test_regression(self):
        market=[i/100 for i in range(-6,6)]
        r=estimate_beta(pd.DataFrame(dict(market=market,stock=[.001+1.5*x for x in market])))
        self.assertAlmostEqual(r["beta"],1.5)
        self.assertAlmostEqual(r["alpha"],.001)
        self.assertAlmostEqual(r["r_squared"],1)
    def test_boundaries(self):
        for weight in (-.1,1):
            with self.assertRaises(ValueError): calculate(CapitalInputs(.04,1,.05,.06,.25,weight))
