import unittest
from io import BytesIO
from openpyxl import load_workbook
from src.cost_of_capital import CapitalInputs
from src.cf02_research import *

class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.a=CapitalInputs(.04,1.4,.05,.05,.2,.2)
    def test_apple(self):
        self.assertEqual(apple_beta()["n"],5)
        self.assertAlmostEqual(apple_returns().stock.iloc[0],1.07)
    def test_brics(self):
        df=brics_comparison(self.a)
        self.assertEqual(len(df),5)
        self.assertAlmostEqual(df.loc[df.country=="China","wacc"].iloc[0],.8*(.04+1.4*.0423+.0091)+.2*.04)
    def test_exports(self):
        self.assertIn("BRICS scenarios",html_report(self.a))
        self.assertIn("Apple beta",load_workbook(BytesIO(excel_report(self.a))).sheetnames)
    def test_missing_debt(self):
        df,cost=debt_facts({"facts":{"us-gaap":{}}},"2023-09-30","2024-09-28","2024-11-01")
        self.assertEqual(len(df),7)
        self.assertIsNone(cost)
    def test_debt(self):
        facts={}
        for tag in ["LongTermDebtCurrent","LongTermDebtNoncurrent","CommercialPaper"]:
            facts[tag]={"units":{"USD":[{"end":end,"filed":"2024-11-01","form":"10-K","val":100000000} for end in ["2023-09-30","2024-09-28"]]}}
        facts["InterestExpense"]={"units":{"USD":[{"start":"2023-10-01","end":"2024-09-28","filed":"2024-11-01","form":"10-K","val":15000000}]}}
        _,cost=debt_facts({"facts":{"us-gaap":facts}},"2023-09-30","2024-09-28","2024-11-01")
        self.assertAlmostEqual(cost,.05)
