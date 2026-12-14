import unittest
import pandas as pd
from src.cost_of_capital import *
from src.capital_data import parse_treasury,parse_returns

class CF02Tests(unittest.TestCase):
    def test_wacc(self):
        a=CapitalInputs(.04,1.4,.05,.05,.2,.2)
        self.assertAlmostEqual(calculate(a)["wacc"],.096)
        self.assertAlmostEqual(calculate(replace_input(a))["wacc"],.112)
    def test_leverage(self):
        self.assertAlmostEqual(relever(unlever(1.4,.25,.2),.25,.2),1.4)
        self.assertAlmostEqual(market_debt_weight(200,800),.2)
        self.assertAlmostEqual(interest_cost(50,900,1100),.05)
    def test_beta(self):
        x=[i/100 for i in range(-10,10)]
        b=estimate_beta(pd.DataFrame({"market":x,"stock":[.001+1.5*v for v in x]}))
        self.assertAlmostEqual(b["beta"],1.5)
        self.assertAlmostEqual(b["r_squared"],1)
    def test_rolling_beta(self):
        import pandas as pd
        from src.cost_of_capital import rolling_beta
        dates=pd.date_range("2020-01-01",periods=36,freq="MS")
        market=[(i-18)/1000 for i in range(36)]
        stock=[.002+1.7*x for x in market]
        out=rolling_beta(pd.DataFrame({"date":dates,"market":market,"stock":stock}),window=12)
        self.assertEqual(len(out),25)
        self.assertAlmostEqual(out.beta.iloc[-1],1.7)
        self.assertEqual(out.observations.iloc[-1],12)
    def test_data(self):
        self.assertAlmostEqual(parse_treasury(b"Date,10 Yr\n01/02/2024,4.0\n").risk_free.iloc[0],.04)
        with self.assertRaises(ValueError):
            parse_returns(b"date,market,stock\n2024-01-01,.01,.02\n2024-01-01,.02,.03\n")
    def test_invalid(self):
        with self.assertRaises(ValueError):
            calculate(CapitalInputs(.04,1,.05,.05,.2,1))
        with self.assertRaises(ValueError):
            dcf_patch(CapitalInputs(.04,1,.05,.05,.2,.2,.02))
    def test_app(self):
        from streamlit.testing.v1 import AppTest
        app=AppTest.from_file(str(__import__("pathlib").Path(__file__).resolve().parents[1] / "app_cf02.py")).run(timeout=30)
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value,"9.60%")
        self.assertEqual(len(app.radio[0].options),4)
        for workspace in app.radio[0].options:
            app.radio[0].set_value(workspace).run(timeout=30)
            self.assertFalse(app.exception, workspace)

def replace_input(a):
    from dataclasses import replace
    return replace(a,country_premium=.02)
