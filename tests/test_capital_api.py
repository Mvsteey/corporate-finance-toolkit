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
