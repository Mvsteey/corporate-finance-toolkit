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
    def test_country_exposure(self):
        zero=brics_comparison(replace(self.a,country_exposure=0))
        self.assertTrue((zero.wacc_increment.abs()<1e-12).all())
        full=brics_comparison(replace(self.a,country_exposure=1))
        self.assertAlmostEqual(full.loc[full.country=="Brazil","wacc_increment"].iloc[0],.8*.0324)
        self.assertEqual(full.loc[full.country=="Russia","rating"].iloc[0],"NR")
    def test_global_comparison(self):
        rows=global_comparison(self.a,[{"country":"Nigeria","country_premium":.06,"source":"Synthetic test","as_of":"2026-01-01"}])
        self.assertEqual(rows.country.iloc[0],"Nigeria")
        self.assertAlmostEqual(rows.wacc_increment.iloc[0],.8*.06)
    def test_catalog(self):
        rows=country_catalog()
        self.assertEqual(len(rows),28)
        self.assertTrue(all(c["verification"]=="Matched published January 5 2026 table" for c in rows))
        self.assertAlmostEqual(next(c for c in rows if c["country"]=="Nigeria")["country_premium"],.0841)
        self.assertTrue(all(c["as_of"]=="2026-01-05" for c in rows))
    def test_market_series(self):
        from src.market_series import market_series
        raw="date,market,value,source,method\n2024-01-01,Global,0.05,Test,Implied\n2023-01-01,Global,0.06,Test,Implied"
        self.assertEqual(market_series(raw,"erp")[0]["value"],.06)
        with self.assertRaises(ValueError):
            market_series(raw.replace("0.05","5"),"erp")
        with self.assertRaises(ValueError):
            market_series(raw+"\n2024-01-01,Global,0.04,Test,Implied","erp")
    def test_asset_beta_series(self):
        from src.market_series import market_series
        from src.cost_of_capital import relever
        rows=market_series("date,market,value,source,method\n2025-01-01,Industry,0.8,Test,Unlevered","asset_beta")
        self.assertAlmostEqual(relever(rows[0]["value"],.25,.2),.96)
    def test_preloaded_erp(self):
        from src.market_series import historical_erp
        rows=historical_erp()
        self.assertEqual(len(rows),13)
        self.assertEqual(rows[0]["date"],"2013-12-31")
        self.assertAlmostEqual(rows[-1]["value"],.0423)
        self.assertTrue(all(r["vintage"]=="January 2026" for r in rows))
    def test_integrated_excel(self):
        from src.integrated_report import integrated_excel
        wb=load_workbook(BytesIO(integrated_excel(self.a,{"Market research":[{"source":"=1+1","value":.05}]})))
        self.assertEqual(wb["Summary"]["B4"].data_type,"f")
        self.assertEqual(wb["Sensitivity"]["B2"].data_type,"f")
        self.assertEqual(wb["Market research"]["A2"].data_type,"s")
    def test_report_snapshots(self):
        from capital_api import IntegratedReport, Assumptions, report_snapshots
        p=IntegratedReport(base=Assumptions(),scenario_overrides={"Test":{"erp":.06}})
        rows=report_snapshots(p)
        self.assertEqual(len(rows["BRICS scenarios"]),5)
        self.assertAlmostEqual(rows["Custom scenarios"][0]["wacc"],.8*(.04+1.4*.06)+.2*.04)
    def test_pdf_report(self):
        from src.pdf_report import integrated_pdf
        data=integrated_pdf(self.a,{"Market research":[{"source":"<test>","value":.05}]})
        self.assertTrue(data.startswith(b"%PDF-"))
        self.assertIn(b"%%EOF",data[-100:])
    def test_exports(self):
        self.assertIn("BRICS scenarios",html_report(self.a))
        self.assertIn("Apple beta",load_workbook(BytesIO(excel_report(self.a))).sheetnames)
    def test_historical_debt(self):
        ends=["2022-09-24","2023-09-30","2024-09-28"]
        facts={tag:{"units":{"USD":[{"end":end,"filed":"2024-11-01","form":"10-K","val":100000000} for end in ends]}} for tag in ["LongTermDebtCurrent","LongTermDebtNoncurrent","CommercialPaper"]}
        facts["InterestExpense"]={"units":{"USD":[{"start":"2022-09-25","end":ends[1],"filed":"2024-11-01","form":"10-K","val":15000000}]}}
        out=historical_debt_costs({"facts":{"us-gaap":facts}},"2024-11-01")
        self.assertEqual(len(out),2)
        self.assertAlmostEqual(out.cost_of_debt.iloc[0],.05)
        self.assertTrue(pd.isna(out.cost_of_debt.iloc[1]))
        self.assertEqual(out.average_debt.iloc[0],300)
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

    def test_industry_benchmarks(self):
        from src.market_series import industry_benchmarks
        rows=industry_benchmarks("asset_beta")
        self.assertEqual(len(rows),10)
        self.assertEqual(rows[0]["firm_count"],52)
        self.assertAlmostEqual(rows[0]["value"],.93)
        self.assertAlmostEqual(industry_benchmarks("beta")[-1]["value"],1.41)

    def test_annual_coverage(self):
        from src.market_series import coverage_report
        raw="date,market,value,source,method\n2023-01-01,Brazil,0.04,Example,Rating\n2025-01-01,Brazil,0.03,Example,Rating"
        report=coverage_report(raw,"crp",2023,2025,["Brazil","India"])
        self.assertEqual(report["markets"][0]["missing_years"],[2024])
        self.assertAlmostEqual(report["markets"][0]["coverage"],2/3)
        self.assertEqual(report["markets"][1]["missing_years"],[2023,2024,2025])
