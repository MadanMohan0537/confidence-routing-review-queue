from __future__ import annotations

from .consistency import ConsistencyComparison
from .models import QueueResult, ThresholdPoint


def markdown_report(
    points: list[ThresholdPoint],
    baseline: QueueResult,
    capacity: QueueResult,
    sensitivity: list[dict],
    correlated: ConsistencyComparison,
    delayed: dict[str, dict],
    reviewer_monitor: dict,
    uncertainty: dict,
) -> str:
    lines = ["# QueueCal threshold report", "", "## Threshold curve", "", "| Threshold | Automation | Auto errors | Error cost | Reviewer hours | Total cost |", "|---:|---:|---:|---:|---:|---:|"]
    for point in points:
        lines.append(f"| {point.threshold:.2f} | {point.automation_rate:.1%} | {point.auto_errors} | ${point.expected_error_cost:.2f} | {point.reviewer_hours:.2f} | ${point.total_cost:.2f} |")
    lines += ["", "## Surge comparison", "", "| Router | Threshold | Reviews | SLA breaches | Breach rate | Max wait | Total cost |", "|---|---:|---:|---:|---:|---:|---:|", f"| Economic-only | {baseline.threshold:.2f} | {baseline.reviewed} | {baseline.sla_breaches} | {baseline.breach_rate:.1%} | {baseline.max_wait_minutes:.1f} min | ${baseline.total_cost:.2f} |", f"| Capacity-aware | {capacity.threshold:.2f} | {capacity.reviewed} | {capacity.sla_breaches} | {capacity.breach_rate:.1%} | {capacity.max_wait_minutes:.1f} min | ${capacity.total_cost:.2f} |", "", "## Service-time sensitivity", ""]
    for row in sensitivity:
        lines.append(f"- {row['multiplier']}× service time: threshold {row['threshold']:.2f}, breach rate {row['breach_rate']:.1%}, total cost ${row['total_cost']:.2f}")
    ratio = (
        f"{correlated.added_reviews_per_caught_error:.2f}"
        if correlated.added_reviews_per_caught_error is not None
        else "not applicable"
    )
    lines += [
        "",
        "## Correlated amount-field review",
        "",
        "| Policy | Reviewed fields | Caught seeded errors |",
        "|---|---:|---:|",
        f"| Independent confidence | {correlated.baseline_reviewed_fields} | {correlated.baseline_caught_errors} |",
        f"| Arithmetic group rule | {correlated.grouped_reviewed_fields} | {correlated.grouped_caught_errors} |",
        "",
        f"- Additional errors caught: {correlated.additional_errors_caught}",
        f"- Extra field reviews: {correlated.extra_field_reviews}",
        f"- Added reviews per additional caught error: {ratio}",
        f"- False-positive group reviews: {correlated.false_positive_group_reviews}",
        f"- Predeclared acceptance passed: {correlated.acceptance_passed}",
        "",
        "## Delayed-label audit",
        "",
        "| Window | Labels | Error labels | Selected threshold | Full-truth regret | Status |",
        "|---:|---:|---:|---:|---:|---|",
    ]
    for name, audit in delayed.items():
        threshold = (
            f"{audit['observed_threshold']:.2f}"
            if audit["observed_threshold"] is not None else "not selected"
        )
        regret = (
            f"${audit['threshold_regret']:.2f}"
            if audit["threshold_regret"] is not None else "not computed"
        )
        lines.append(
            f"| {name.removeprefix('day_')} days | "
            f"{audit['labels_received']}/{audit['decision_denominator']} | "
            f"{audit['errors_observed']}/{audit['error_denominator']} | "
            f"{threshold} | {regret} | {audit['status']} |"
        )
    lines += [
        "",
        "## Reviewer behavior monitor",
        "",
        "| Reviewer key | Controls | Misses | Miss rate | Alert eligible | Advisory alert |",
        "|---|---:|---:|---:|---|---|",
    ]
    for row in reviewer_monitor["reviewers"]:
        lines.append(
            f"| {row['reviewer_key']} | {row['control_denominator']} | "
            f"{row['control_misses']} | {row['control_miss_rate']:.1%} | "
            f"{row['eligible_for_alert']} | {row['advisory_alert']} |"
        )
    lines += [
        "",
        f"- Seeded rubber-stampers detected: {reviewer_monitor['detected_seeded_rubber_stampers']}/{reviewer_monitor['seeded_rubber_stampers']}",
        f"- False alerts: {reviewer_monitor['false_alerts']}/{reviewer_monitor['non_seeded_reviewers']}",
        f"- Control denominator: {reviewer_monitor['control_denominator']}",
        f"- Predeclared acceptance passed: {reviewer_monitor['acceptance_passed']}",
        "- Alerts are advisory and require human investigation; they are not employment decisions.",
    ]
    lines += [
        "",
        "## Cost uncertainty bands",
        "",
        f"- Status: {uncertainty['status']}",
        f"- Scenario denominator: {uncertainty['scenario_denominator']}",
        f"- Regret tolerance: {uncertainty['regret_tolerance']:.0%}",
        f"- Robust thresholds: {uncertainty['robust_thresholds'] or 'none'}",
        f"- Recommended threshold: {uncertainty['recommended_threshold'] if uncertainty['recommended_threshold'] is not None else 'none while unstable'}",
        f"- Diagnostic least-regret threshold: {uncertainty['least_regret_threshold']:.2f}",
        f"- Its worst-case relative regret: {uncertainty['least_regret_worst_case']:.1%}",
        "- Cost bounds are assumptions, not statistical confidence intervals.",
    ]
    lines += [
        "",
        "> Synthetic data and assumed costs demonstrate the decision method; they do not establish production performance.",
    ]
    return "\n".join(lines) + "\n"

