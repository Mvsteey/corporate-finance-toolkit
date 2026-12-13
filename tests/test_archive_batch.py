import tempfile
import unittest
from pathlib import Path
from openpyxl import Workbook
from src.archive_batch import batch
from src.research_library import library
class BatchTests(unittest.TestCase):
    def test_batch(self):
        with tempfile.TemporaryDirectory() as d:
            raw=Path(d)/"raw"; raw.mkdir()
            root=Path(d)/"library"
            w=Workbook(); w.active.append(["Market","CRP"]); w.active.append(["Brazil",4]); w.save(raw/"test.xlsx")
            e=dict(filename="test.xlsx",output="2025.csv",sheet="Sheet",header=0,market_column="Market",value_column="CRP",vintage="2025-01-01",source="Synthetic test",kind="crp",unit="percent")
            with self.assertRaises(ValueError): batch([e,dict(e,output="duplicate.csv")],raw,root)
            self.assertEqual(library("crp",root),[])
            result=batch([e],raw,root)
            self.assertEqual(result[0]["rows"],1)
            self.assertAlmostEqual(library("crp",root)[0]["value"],.04)
            self.assertTrue((root/"crp"/"2025.csv.manifest.json").exists())
