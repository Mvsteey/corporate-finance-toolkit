import unittest
import tempfile
from pathlib import Path
from src.research_library import library
class LibraryTests(unittest.TestCase):
    def test_library(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"crp").mkdir()
            (root/"crp"/"2025.csv").write_text("date,market,value,source,method\n2025-01-01,Brazil,0.04,Example,Rating\n")
            self.assertEqual(library("crp",root)[0]["market"],"Brazil")
            self.assertEqual(library("beta",root),[])
            (root/"crp"/"duplicate.csv").write_text((root/"crp"/"2025.csv").read_text())
            with self.assertRaises(ValueError): library("crp",root)
