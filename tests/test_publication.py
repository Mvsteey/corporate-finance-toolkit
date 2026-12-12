import json
import unittest
from pathlib import Path
from src.dcf import Assumptions,value
from src.analytics import sensitivity,bridge,historical_metrics
from src.sec import statements
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]
class PublicationTests(unittest.TestCase):
    def test_sensitivity_bridge(self):
        a=Assumptions(**json.loads((ROOT/"data/apple_fy2024.json").read_text()))
        r=value(a)
        self.assertAlmostEqual(sensitivity(a,[r["wacc"]],[a.terminal_growth])[0][0],r["price"])
        self.assertIsNone(sensitivity(a,[.01],[.02])[0][0])
        b=bridge(a)
        self.assertAlmostEqual(sum(b[:-1]),b[-1])
    def test_missing_facts(self):
        s=statements({"facts":{"us-gaap":{}}},"2024-09-28","2024-11-01")
        self.assertIsNone(s["assets"]["value"])
        self.assertIsNone(s["revenue"]["value"])
    def test_history(self):
        r=historical_metrics([dict(end="2024",revenue=100,ebit=20,assets=80,liabilities=50,equity=30)])
        self.assertEqual(r[0]["balance_residual"],0)
        self.assertEqual(r[0]["ebit_margin"],.2)
    def test_app(self):
        app=AppTest.from_file(str(ROOT/"app.py"),default_timeout=60).run()
        self.assertFalse(app.exception)
        app.sidebar.selectbox[0].select("Apple FY2024").run()
        self.assertFalse(app.exception)
        self.assertEqual([t.label for t in app.tabs],["Overview","Financials","Valuation","Risk analysis","Data sources"])
        self.assertEqual(app.metric[2].value,"$98.74")
        next(b for b in app.button if b.label=="Run simulation").click().run()
        self.assertFalse(app.exception)
        self.assertTrue(any(m.label=="MEDIAN" for m in app.metric))
