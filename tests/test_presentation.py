import unittest
import pandas as pd
from types import SimpleNamespace
from src.presentation import money, report_html

class PresentationTests(unittest.TestCase):
    def test_units(self):
        self.assertEqual(money(1487133.49,True),"$1.487T")
        self.assertEqual(money(1000,False),"1,000.00")
    def test_report(self):
        html=report_html("<script>",SimpleNamespace(margin=.2),dict(enterprise_value=100,equity_value=90,price=9,wacc=.1),pd.DataFrame({"fcff":[10]}),pd.DataFrame([[9]]),[{"scenario":"Base","value_per_share":9}],False)
        self.assertIn("&lt;script&gt;",html)
        self.assertNotIn("<script>",html)
        self.assertIn("9.00",html)
        self.assertIn("Sensitivity",html)
