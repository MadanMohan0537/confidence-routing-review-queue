from __future__ import annotations

from dataclasses import replace

from .calibration import calibrate, expected_calibration_error
from .consistency import compare_correlated_review, synthetic_amount_receipts
from .data import synthetic_receipts
from .delayed import delayed_label_audit, synthetic_corrections
from .economics import economic_choice, sweep
from .queue import capacity_aware_choice, simulate_queue
from .report import markdown_report
from .review import review_queue
from .reviewer_monitor import reviewer_behavior_experiment
from .uncertainty import cost_uncertainty_audit


THRESHOLDS = [0.45, 0.55, 0.65, 0.75, 0.85, 0.90]


def run_demo() -> dict:
    raw = synthetic_receipts()
    calibrated = calibrate(raw)
    points = sweep(calibrated, THRESHOLDS)
    economical = economic_choice(points)
    surge = synthetic_receipts(arrival_scale=3.0)
    surge_calibrated = calibrate(surge)
    baseline = simulate_queue(surge_calibrated, economical.threshold, reviewers=2)
    capacity = capacity_aware_choice(surge_calibrated, THRESHOLDS, reviewers=2)
    sensitivity = []
    for multiplier in (0.75, 1.0, 1.5):
        variant = [replace(row, review_minutes=row.review_minutes * multiplier) for row in surge_calibrated]
        result = capacity_aware_choice(variant, THRESHOLDS, reviewers=2)
        sensitivity.append({"multiplier": multiplier, "threshold": result.threshold, "breach_rate": result.breach_rate, "total_cost": result.total_cost})
    correlated = compare_correlated_review(synthetic_amount_receipts())
    labels = synthetic_corrections(calibrated)
    delayed = {
        f"day_{day}": delayed_label_audit(
            calibrated, labels, THRESHOLDS, window_days=day
        )
        for day in (1, 7, 14)
    }
    reviewer_monitor = reviewer_behavior_experiment()
    uncertainty = cost_uncertainty_audit(
        calibrated, THRESHOLDS,
        error_cost_multipliers=(0.1, 1.0, 2.0),
        review_hourly_costs=(15.0, 60.0, 100.0),
        regret_tolerance=0.15,
    )
    return {
        "records": len(calibrated),
        "raw_ece": expected_calibration_error(raw),
        "calibrated_ece": expected_calibration_error(calibrated),
        "economic_threshold": economical.threshold,
        "baseline": baseline,
        "capacity_aware": capacity,
        "sla_breaches_avoided": baseline.sla_breaches - capacity.sla_breaches,
        "sensitivity": sensitivity,
        "queue_preview": review_queue(calibrated, capacity.threshold)[:10],
        "correlated_review": correlated,
        "delayed_label_audit": delayed,
        "reviewer_behavior_monitor": reviewer_monitor,
        "cost_uncertainty": uncertainty,
        "markdown": markdown_report(
            points, baseline, capacity, sensitivity, correlated, delayed,
            reviewer_monitor, uncertainty,
        ),
    }

