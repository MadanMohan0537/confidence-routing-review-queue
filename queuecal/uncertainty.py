"""Cost-scenario uncertainty bands for threshold decisions."""

from __future__ import annotations

from dataclasses import replace
from itertools import product
import math

from .economics import threshold_point
from .models import FieldPrediction


def cost_uncertainty_audit(
    rows: list[FieldPrediction],
    thresholds: list[float],
    *,
    error_cost_multipliers: tuple[float, ...],
    review_hourly_costs: tuple[float, ...],
    regret_tolerance: float = 0.15,
) -> dict:
    """Find thresholds that stay within a relative regret bound in all scenarios."""
    if not rows:
        raise ValueError("rows must not be empty")
    if not thresholds or len(set(thresholds)) != len(thresholds):
        raise ValueError("thresholds must be nonempty and unique")
    if any(not math.isfinite(value) or not 0 <= value <= 1 for value in thresholds):
        raise ValueError("thresholds must be finite values between zero and one")
    if not error_cost_multipliers or any(
        not math.isfinite(value) or value <= 0 for value in error_cost_multipliers
    ):
        raise ValueError("error cost multipliers must be positive and finite")
    if not review_hourly_costs or any(
        not math.isfinite(value) or value <= 0 for value in review_hourly_costs
    ):
        raise ValueError("review hourly costs must be positive and finite")
    if not math.isfinite(regret_tolerance) or not 0 <= regret_tolerance <= 1:
        raise ValueError("regret tolerance must be between zero and one")

    ordered_thresholds = sorted(thresholds)
    scenarios: list[dict] = []
    regrets_by_threshold = {threshold: [] for threshold in ordered_thresholds}
    robust = set(ordered_thresholds)
    for error_multiplier, review_cost in product(
        error_cost_multipliers, review_hourly_costs
    ):
        adjusted = [
            replace(row, error_cost=row.error_cost * error_multiplier)
            for row in rows
        ]
        points = [
            threshold_point(adjusted, threshold, review_cost)
            for threshold in ordered_thresholds
        ]
        optimum = min(points, key=lambda point: (point.total_cost, point.threshold))
        costs = {point.threshold: point.total_cost for point in points}
        regrets = {
            threshold: ((cost - optimum.total_cost) / optimum.total_cost
                        if optimum.total_cost else 0.0)
            for threshold, cost in costs.items()
        }
        acceptable = sorted(
            threshold for threshold, regret in regrets.items()
            if regret <= regret_tolerance
        )
        robust &= set(acceptable)
        for threshold, regret in regrets.items():
            regrets_by_threshold[threshold].append(regret)
        scenarios.append({
            "error_cost_multiplier": error_multiplier,
            "review_hourly_cost": review_cost,
            "optimal_threshold": optimum.threshold,
            "optimal_total_cost": optimum.total_cost,
            "acceptable_thresholds": acceptable,
            "threshold_costs": costs,
        })

    worst_case = {
        threshold: max(regrets) for threshold, regrets in regrets_by_threshold.items()
    }
    least_regret = min(worst_case, key=lambda threshold: (worst_case[threshold], threshold))
    robust_thresholds = sorted(robust)
    recommendation = (
        min(robust_thresholds, key=lambda threshold: (worst_case[threshold], threshold))
        if robust_thresholds else None
    )
    optimal_counts = {
        threshold: sum(row["optimal_threshold"] == threshold for row in scenarios)
        for threshold in ordered_thresholds
    }
    return {
        "status": "robust" if robust_thresholds else "unstable",
        "recommended_threshold": recommendation,
        "robust_thresholds": robust_thresholds,
        "least_regret_threshold": least_regret,
        "least_regret_worst_case": worst_case[least_regret],
        "regret_tolerance": regret_tolerance,
        "scenario_denominator": len(scenarios),
        "error_cost_multipliers": list(error_cost_multipliers),
        "review_hourly_costs": list(review_hourly_costs),
        "optimal_threshold_counts": optimal_counts,
        "worst_case_regret_by_threshold": worst_case,
        "scenarios": scenarios,
        "limitations": [
            "Bounds are business-owned assumptions, not confidence intervals.",
            "An empty robust region declares instability; it does not prove every threshold unsafe.",
            "The least-regret threshold is diagnostic and is not a recommendation when status is unstable.",
        ],
    }
