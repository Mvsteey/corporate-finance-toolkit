import io
import tempfile
import unittest
from pathlib import Path
from src.archive_acquisition import acquire
class Response(io.BytesIO):
    def geturl(self): return "https://pages.stern.nyu.edu/test.xlsx"
class AcquisitionTests(unittest.TestCase):
    def test_signature(self):
        entries=[dict(url="https://pages.stern.nyu.edu/test.xlsx",filename="test.xlsx",vintage="2025-01-01")]
        with tempfile.TemporaryDirectory() as d:
            result=acquire(entries,d,lambda *a,**k:Response(b"<html>error</html>"))
            self.assertEqual(result[0]["status"],"failed")
            self.assertFalse((Path(d)/"test.xlsx").exists())
            result=acquire(entries,d,lambda *a,**k:Response(b"PK\x03\x04synthetic"))
            self.assertEqual(result[0]["status"],"downloaded")
            self.assertIn("sha256",result[0])
