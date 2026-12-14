import tempfile
import unittest
from pathlib import Path
from src.research_library import library
from src.research_inventory import inventory
from src.market_series import coverage_report

class CashAdjustedBetaTests(unittest.TestCase):
    def test_separate_series(self):
        raw="date,market,value,source,method\n2021-12-31,Global / Example,1.57,workbook,Cash adjusted\n2025-01-05,Global / Example,1.24,workbook,Cash adjusted\n"
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            folder=root/"cash_adjusted_beta"
            folder.mkdir()
            (folder/"example.csv").write_text(raw)
            self.assertEqual(len(library("cash_adjusted_beta",root)),2)
            self.assertEqual(library("asset_beta",root),[])
            self.assertEqual(next(x for x in inventory(root) if x["kind"]=="cash_adjusted_beta")["observations"],2)
            self.assertEqual(coverage_report(raw,"cash_adjusted_beta",2021,2025,["Global / Example"])["markets"][0]["missing_years"],[2022,2023,2024])
