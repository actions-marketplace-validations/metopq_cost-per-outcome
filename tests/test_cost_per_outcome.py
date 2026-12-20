import unittest
from cost_per_outcome.core import analyze_ledger

class TestCostPerOutcome(unittest.TestCase):
    def test_cpo_and_waste_calculation(self):
        runs = [
            {"agent": "coder", "cost_usd": 1.0, "accepted": True, "retries": 0},
            {"agent": "coder", "cost_usd": 3.0, "accepted": False, "retries": 2},
            {"agent": "support", "cost_usd": 0.5, "accepted": True, "retries": 0},
        ]
        res = analyze_ledger(runs, max_cpo_usd=2.0)
        self.assertEqual(res["agents"]["coder"]["cost_per_outcome_usd"], 4.0)
        self.assertEqual(res["agents"]["coder"]["waste_pct"], 75.0)
        self.assertEqual(len(res["alerts"]), 1)

if __name__ == "__main__":
    unittest.main()
