import tempfile
import unittest
from pathlib import Path
from openpyxl import Workbook
from src.archive_normalizer import normalize

class ArchiveTests(unittest.TestCase):
    def test_normalize(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"synthetic.xlsx"
            w=Workbook()
            s=w.active
            s.append(["Country","CRP"])
            s.append(["Brazil",4])
            s.append(["India",None])
            w.save(p)
            csv,meta=normalize(p,"Sheet",0,"Country","CRP","2025-01-01","Synthetic","crp","percent")
            self.assertIn("Brazil,0.04",csv)
            self.assertEqual(meta["missing"],["India"])
            self.assertEqual(meta["rows"],1)
