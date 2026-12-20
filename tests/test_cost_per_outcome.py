import unittest
from cost_per_outcome.core import analyze_ledger, to_markdown

class TestCostPerOutcome(unittest.TestCase):
    def test_cpo_roi_percentiles_and_markdown(self):
        runs = [
            {"agent": "coder", "cost_usd": 1.0, "value_usd": 10.0, "accepted": True, "retries": 0},
            {"agent": "coder", "cost_usd": 3.0, "value_usd": 0.0, "accepted": False, "retries": 2},
        ]
        res = analyze_ledger(runs, max_cpo_usd=2.0)
        self.assertEqual(res["agents"]["coder"]["cost_per_outcome_usd"], 4.0)
        self.assertEqual(res["agents"]["coder"]["net_roi_usd"], 6.0)
        self.assertEqual(res["agents"]["coder"]["p95_cost_usd"], 3.0)
        self.assertIn("Cost Per Outcome Report", to_markdown(res))

if __name__ == "__main__":
    unittest.main()
