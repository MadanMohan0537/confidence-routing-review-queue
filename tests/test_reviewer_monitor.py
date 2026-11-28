import unittest

from queuecal.demo import run_demo
from queuecal.reviewer_monitor import (
    ReviewEvent,
    monitor_reviewer_behavior,
    reviewer_behavior_experiment,
    synthetic_reviewer_events,
)


class ReviewerBehaviorMonitorTests(unittest.TestCase):
    def test_fixture_is_reproducible_and_controls_are_not_named(self):
        events = synthetic_reviewer_events()
        self.assertEqual(events, synthetic_reviewer_events())
        self.assertEqual(48, len(events))
        self.assertTrue(all("control" not in event.decision_id for event in events))

    def test_seeded_rubber_stamper_is_detected(self):
        report = reviewer_behavior_experiment()
        self.assertEqual(1, report["detected_seeded_rubber_stampers"])
        self.assertEqual(1, report["seeded_rubber_stampers"])

    def test_no_false_alerts_on_non_seeded_reviewers(self):
        report = reviewer_behavior_experiment()
        self.assertEqual(0, report["false_alerts"])
        self.assertEqual(2, report["non_seeded_reviewers"])
        self.assertTrue(report["acceptance_passed"])

    def test_reviewer_rows_publish_denominators(self):
        report = reviewer_behavior_experiment()
        self.assertEqual(3, report["reviewer_denominator"])
        self.assertEqual(24, report["control_denominator"])
        self.assertTrue(all(row["control_denominator"] == 8 for row in report["reviewers"]))

    def test_alert_obeys_predeclared_false_alert_bound(self):
        report = reviewer_behavior_experiment()
        alerted = [row for row in report["reviewers"] if row["advisory_alert"]]
        self.assertEqual(1, len(alerted))
        self.assertLessEqual(
            alerted[0]["false_alert_probability_under_assumption"],
            report["policy"]["false_alert_bound"],
        )

    def test_too_few_controls_cannot_alert(self):
        events = [ReviewEvent(f"case-{i}", "reviewer-x", True, True) for i in range(7)]
        row = monitor_reviewer_behavior(events)["reviewers"][0]
        self.assertFalse(row["eligible_for_alert"])
        self.assertFalse(row["advisory_alert"])

    def test_invalid_and_duplicate_events_fail_closed(self):
        event = ReviewEvent("case-1", "reviewer-x", True, True)
        with self.assertRaisesRegex(ValueError, "unique"):
            monitor_reviewer_behavior([event, event])
        with self.assertRaises(ValueError):
            monitor_reviewer_behavior([], minimum_controls=8)
        with self.assertRaises(ValueError):
            monitor_reviewer_behavior([event], alert_miss_rate=1.1)

    def test_demo_and_markdown_expose_advisory_result(self):
        report = run_demo()
        self.assertTrue(report["reviewer_behavior_monitor"]["acceptance_passed"])
        self.assertIn("## Reviewer behavior monitor", report["markdown"])
        self.assertIn("1/1", report["markdown"])


if __name__ == "__main__":
    unittest.main()
