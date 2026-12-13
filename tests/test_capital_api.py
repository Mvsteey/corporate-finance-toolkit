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
    def test_apple(self):
        self.assertEqual(self.client.get("/api/apple").json()["statistics"]["n"],5)
    def test_export(self):
        self.assertEqual(self.client.post("/api/export/xlsx",json={}).content[:2],b"PK")
