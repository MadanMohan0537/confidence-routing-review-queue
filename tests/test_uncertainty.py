import unittest

from queuecal.calibration import calibrate
from queuecal.data import synthetic_receipts
from queuecal.demo import THRESHOLDS, run_demo
from queuecal.uncertainty import cost_uncertainty_audit


class CostUncertaintyTests(unittest.TestCase):
    def setUp(self):
        self.rows = calibrate(synthetic_receipts())

    def audit(self, **kwargs):
        defaults = {
            "error_cost_multipliers": (0.1, 1.0, 2.0),
            "review_hourly_costs": (15.0, 60.0, 100.0),
            "regret_tolerance": 0.15,
        }
        defaults.update(kwargs)
        return cost_uncertainty_audit(self.rows, THRESHOLDS, **defaults)

    def test_broad_business_bounds_declare_instability(self):
        result = self.audit()
        self.assertEqual("unstable", result["status"])
        self.assertIsNone(result["recommended_threshold"])
        self.assertEqual([], result["robust_thresholds"])

    def test_scenario_denominator_and_optima_are_exposed(self):
        result = self.audit()
        self.assertEqual(9, result["scenario_denominator"])
        self.assertEqual(9, sum(result["optimal_threshold_counts"].values()))
        self.assertGreater(len({row["optimal_threshold"] for row in result["scenarios"]}), 1)

    def test_least_regret_threshold_is_diagnostic_only(self):
        result = self.audit()
        self.assertIn(result["least_regret_threshold"], THRESHOLDS)
        self.assertGreater(result["least_regret_worst_case"], result["regret_tolerance"])
        self.assertIsNone(result["recommended_threshold"])

    def test_narrow_bounds_can_produce_robust_region(self):
        result = self.audit(
            error_cost_multipliers=(1.0,), review_hourly_costs=(30.0,),
        )
        self.assertEqual("robust", result["status"])
        self.assertIsNotNone(result["recommended_threshold"])
        self.assertIn(result["recommended_threshold"], result["robust_thresholds"])

    def test_demo_exports_uncertainty_evidence(self):
        result = run_demo()["cost_uncertainty"]
        self.assertEqual("unstable", result["status"])
        self.assertEqual(9, result["scenario_denominator"])

    def test_invalid_contracts_fail_closed(self):
        invalid = [
            {"thresholds": []},
            {"error_cost_multipliers": (0,)},
            {"review_hourly_costs": ()},
            {"regret_tolerance": 1.1},
        ]
        for change in invalid:
            args = {
                "rows": self.rows, "thresholds": THRESHOLDS,
                "error_cost_multipliers": (1.0,),
                "review_hourly_costs": (30.0,), "regret_tolerance": 0.15,
            }
            args.update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                cost_uncertainty_audit(**args)


if __name__ == "__main__":
    unittest.main()
