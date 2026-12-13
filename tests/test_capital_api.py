import unittest
from fastapi.testclient import TestClient
from capital_api import app
class CapitalAPITests(unittest.TestCase):
    def setUp(self): self.client=TestClient(app)
    def test_model(self):
        r=self.client.post("/api/model",json={})
        self.assertEqual(r.status_code,200)
        self.assertAlmostEqual(r.json()["wacc"],.096)
        self.assertEqual(len(r.json()["brics"]),5)
    def test_invalid(self):
        self.assertEqual(self.client.post("/api/model",json={"debt_weight":1}).status_code,422)
    def test_configurable_scenarios(self):
        payload={"base":{},"scenarios":{"Upside":{"erp":0.04,"debt_cost":0.04},"Stress":{"erp":0.07,"debt_cost":0.08,"debt_weight":0.3}}}
        r=self.client.post("/api/scenarios",json=payload)
        self.assertEqual(r.status_code,200)
        rows={x["name"]:x for x in r.json()["scenarios"]}
        self.assertLess(rows["Upside"]["wacc"],r.json()["base_wacc"])
        self.assertGreater(rows["Stress"]["wacc"],r.json()["base_wacc"])
        self.assertAlmostEqual(rows["Stress"]["delta_wacc"],rows["Stress"]["wacc"]-r.json()["base_wacc"])
    def test_scenario_rejects_unknown_assumption(self):
        r=self.client.post("/api/scenarios",json={"base":{},"scenarios":{"Bad":{"made_up":1}}})
        self.assertEqual(r.status_code,422)
    def test_apple(self):
        self.assertEqual(self.client.get("/api/apple").json()["statistics"]["n"],5)
    def test_export(self):
        self.assertEqual(self.client.post("/api/export/xlsx",json={}).content[:2],b"PK")
    def test_integrated_exports(self):
        from io import BytesIO
        from openpyxl import load_workbook
        payload={"base":{"erp":.06},"scenario_overrides":{"Stress":{"erp":.08}},"country_inputs":[{"country":"Test","country_premium":.02,"source":"Synthetic","as_of":"2026-01-01"}],"debt_history":[{"period_end":"2025-12-31","cost_of_debt":.05}]}
        x=self.client.post("/api/report/xlsx",json=payload)
        self.assertEqual(x.status_code,200)
        wb=load_workbook(BytesIO(x.content))
        self.assertEqual(wb["Assumptions"]["B4"].value,.06)
        self.assertIn("Historical debt",wb.sheetnames)
        self.assertIn("BRICS scenarios",wb.sheetnames)
        self.assertIn("Country comparisons",wb.sheetnames)
        self.assertEqual(wb["Summary"]["B4"].data_type,"f")
        p=self.client.post("/api/report/pdf",json=payload)
        self.assertEqual(p.status_code,200)
        self.assertTrue(p.content.startswith(b"%PDF-"))
    def test_report_invalid_inputs(self):
        for kind in ("xlsx","pdf"):
            self.assertEqual(self.client.post("/api/report/"+kind,json={"base":{"debt_weight":1}}).status_code,422)
