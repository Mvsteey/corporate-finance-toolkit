import tempfile
import unittest
from pathlib import Path
from src.research_inventory import inventory
class InventoryTests(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/"crp").mkdir()
            (root/"crp"/"sample.csv").write_text("date,market,value,source,method\n2025-01-01,Brazil,0.04,Test,Rating\n")
            row=inventory(root)[0]
            self.assertEqual(row["observations"],1)
            self.assertNotIn(2025,row["brics_missing"]["Brazil"])
            self.assertIn(2025,row["brics_missing"]["India"])
            self.assertEqual(inventory(root)[1]["status"],"No installed data")
