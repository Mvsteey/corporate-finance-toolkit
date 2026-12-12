import unittest
from src.sec import historical_statements

class AuditTests(unittest.TestCase):
    def test_end_filter_precedes_year_limit(self):
        rows=[dict(start=f"{y-1}-01-01",end=f"{y-1}-12-31",filed=f"{y}-02-01",form="10-K",val=1000000) for y in range(2018,2026)]
        payload={"facts":{"us-gaap":{"Revenues":{"units":{"USD":rows}}}}}
        result=historical_statements(payload,"2025-12-31",years=2,end="2020-12-31")
        self.assertEqual(list(result),["2019-12-31","2020-12-31"])
