import unittest
import json
from pathlib import Path
from src.dcf import Assumptions,value
from src.sec import annual_fact
from src.simulation import simulate

class Extensions(unittest.TestCase):
    def test_point_in_time(self):
        rows=[dict(start="2023-10-01",end="2024-09-28",filed="2024-11-01",form="10-K",val=1000000),dict(start="2023-10-01",end="2024-09-28",filed="2025-11-01",form="10-K",val=2000000)]
        p={"facts":{"us-gaap":{"Revenues":{"units":{"USD":rows}}}}}
        self.assertEqual(annual_fact(p,["Revenues"],"2024-09-28","2024-11-01")["value"],1)
        with self.assertRaises(ValueError):
            annual_fact(p,["Revenues"],"2024-09-28","2024-10-01")
    def test_simulation(self):
        a=Assumptions(**json.loads((Path(__file__).resolve().parents[1]/"data/apple_fy2024.json").read_text()))
        r=simulate(a,100,42)
        self.assertEqual(r,simulate(a,100,42))
        self.assertEqual(r["accepted"]+r["rejected"],100)
        self.assertLessEqual(r["p05"],r["median"])
        self.assertLessEqual(r["median"],r["p95"])
        z=simulate(a,10,42,0,0,0,0)
        self.assertAlmostEqual(z["median"],value(a)["price"])
