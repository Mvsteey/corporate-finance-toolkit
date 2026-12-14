import unittest
from src.cost_of_capital import CapitalInputs
from src.historical_countries import compare, options

class HistoricalCountryTests(unittest.TestCase):
    def test_exact_date_and_missing(self):
        a = CapitalInputs(risk_free=.04,beta=1.2,erp=.05,debt_cost=.06,tax=.25,debt_weight=.3)
        rows = [{"market":"Nigeria","date":"2026-02-16","value":.08,"source":"fixture","method":"rating"},
                {"market":"Russia","date":"2023-01-01","value":.12,"source":"fixture","method":"rating"}]
        result = compare(a,"2026-02-16",["Nigeria","Russia"],rows)
        self.assertAlmostEqual(result[0]["wacc"], .1395)
        assert result[0]["source"] == "fixture"
        assert result[1]["wacc"] is None
        assert result[1]["country_premium"] is None
        assert options(rows)["dates"] == ["2026-02-16","2023-01-01"]
