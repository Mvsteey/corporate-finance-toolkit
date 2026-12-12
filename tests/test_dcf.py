import json
import unittest
from dataclasses import replace
from pathlib import Path
from src.dcf import Assumptions, forecast, value, wacc, present_value, value_fcfe

class DCFTests(unittest.TestCase):
    def setUp(self):
        d=json.loads((Path(__file__).resolve().parents[1]/"data/dcf_example.json").read_text())
        d["growth"]=tuple(d["growth"])
        self.a=Assumptions(**d)
    def test_wacc(self):
        self.assertAlmostEqual(wacc(self.a),0.0825)
    def test_perpetuity(self):
        pv,tv=present_value([110],0.1,0,110)
        self.assertAlmostEqual(pv,100)
        self.assertAlmostEqual(tv,1000)
    def test_first_year(self):
        self.assertAlmostEqual(forecast(self.a)[0]["fcff"],117.6)
    def test_bridge(self):
        r=value(self.a)
        self.assertAlmostEqual(r["equity_value"],r["enterprise_value"]-170)
        self.assertAlmostEqual(r["price"],r["equity_value"]/100)
    def test_discount_rate(self):
        self.assertLess(value(replace(self.a,erp=0.07))["price"],value(self.a)["price"])
    def test_invalid_terminal(self):
        with self.assertRaises(ValueError):
            value(replace(self.a,terminal_growth=0.09))
    def test_fcfe(self):
        self.assertAlmostEqual(value_fcfe([110],110,0.1,0,100),11)
    def test_terminal_reinvestment(self):
        r=forecast(self.a)
        self.assertAlmostEqual(r[-1]["delta_nwc"],r[-2]["revenue"]*0.025*0.15)

if __name__=="__main__":
    unittest.main()
