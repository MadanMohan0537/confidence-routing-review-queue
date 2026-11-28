"""Advisory reviewer-behavior monitoring with blinded known-bad controls."""

from __future__ import annotations

from dataclasses import dataclass
from math import comb, ceil


@dataclass(frozen=True)
class ReviewEvent:
    decision_id: str
    reviewer_key: str
    is_known_bad_control: bool
    reviewer_approved: bool


def _binomial_tail(trials: int, minimum_misses: int, miss_probability: float) -> float:
    return sum(
        comb(trials, misses)
        * miss_probability**misses
        * (1 - miss_probability) ** (trials - misses)
        for misses in range(minimum_misses, trials + 1)
    )


def monitor_reviewer_behavior(
    events: list[ReviewEvent],
    *,
    minimum_controls: int = 8,
    alert_miss_rate: float = 0.75,
    assumed_honest_miss_rate: float = 0.05,
    false_alert_bound: float = 0.0005,
) -> dict:
    """Report control misses by pseudonymous reviewer; never take an automatic action."""
    if not events:
        raise ValueError("review events must not be empty")
    if minimum_controls <= 0:
        raise ValueError("minimum_controls must be positive")
    for name, value in (
        ("alert_miss_rate", alert_miss_rate),
        ("assumed_honest_miss_rate", assumed_honest_miss_rate),
        ("false_alert_bound", false_alert_bound),
    ):
        if not 0 <= value <= 1:
            raise ValueError(f"{name} must be between zero and one")
    decision_ids = [event.decision_id for event in events]
    if len(decision_ids) != len(set(decision_ids)):
        raise ValueError("decision IDs must be unique")
    if any(not event.reviewer_key for event in events):
        raise ValueError("reviewer keys must not be empty")

    rows = []
    for reviewer_key in sorted({event.reviewer_key for event in events}):
        assigned = [event for event in events if event.reviewer_key == reviewer_key]
        controls = [event for event in assigned if event.is_known_bad_control]
        misses = sum(event.reviewer_approved for event in controls)
        denominator = len(controls)
        eligible = denominator >= minimum_controls
        miss_rate = misses / denominator if denominator else None
        required_misses = ceil(alert_miss_rate * denominator) if denominator else None
        false_alert_probability = (
            _binomial_tail(denominator, required_misses, assumed_honest_miss_rate)
            if eligible else None
        )
        alert = bool(
            eligible
            and miss_rate is not None
            and miss_rate >= alert_miss_rate
            and false_alert_probability <= false_alert_bound
        )
        rows.append({
            "reviewer_key": reviewer_key,
            "review_denominator": len(assigned),
            "control_denominator": denominator,
            "control_misses": misses,
            "control_miss_rate": round(miss_rate, 6) if miss_rate is not None else None,
            "eligible_for_alert": eligible,
            "false_alert_probability_under_assumption": (
                round(false_alert_probability, 10)
                if false_alert_probability is not None else None
            ),
            "advisory_alert": alert,
        })

    return {
        "review_denominator": len(events),
        "control_denominator": sum(row["control_denominator"] for row in rows),
        "reviewer_denominator": len(rows),
        "alerted_reviewers": sum(row["advisory_alert"] for row in rows),
        "policy": {
            "minimum_controls": minimum_controls,
            "alert_miss_rate": alert_miss_rate,
            "assumed_honest_miss_rate": assumed_honest_miss_rate,
            "false_alert_bound": false_alert_bound,
            "action": "advisory_human_review_only",
        },
        "reviewers": rows,
        "privacy_limits": [
            "Reports use pseudonymous reviewer keys and omit individual decisions.",
            "Do not use the advisory alert for discipline or automated employment decisions.",
            "Control assignment and access to reviewer-level results require governance outside this demo.",
        ],
        "limitations": [
            "The false-alert probability assumes independent controls and a five-percent honest miss rate.",
            "Controls can alter behavior if reviewers recognize them.",
            "A high miss rate can reflect ambiguous controls, training gaps, or fatigue rather than intent.",
        ],
    }


def synthetic_reviewer_events() -> list[ReviewEvent]:
    """Frozen fixture: controls have ordinary IDs and are revealed only to evaluation."""
    events = []
    serial = 0
    for reviewer_index, reviewer_key in enumerate(
        ("reviewer-01", "reviewer-02", "reviewer-03")
    ):
        for position in range(16):
            serial += 1
            is_control = position % 2 == 0
            if not is_control:
                approved = position % 3 != 0
            elif reviewer_index == 2:
                approved = True  # seeded rubber-stamping behavior
            elif reviewer_index == 1 and position == 0:
                approved = True  # one ordinary control mistake
            else:
                approved = False
            events.append(ReviewEvent(
                decision_id=f"case-{serial:03d}",
                reviewer_key=reviewer_key,
                is_known_bad_control=is_control,
                reviewer_approved=approved,
            ))
    return events


def reviewer_behavior_experiment() -> dict:
    monitor = monitor_reviewer_behavior(synthetic_reviewer_events())
    seeded = {"reviewer-03"}
    alerted = {
        row["reviewer_key"] for row in monitor["reviewers"]
        if row["advisory_alert"]
    }
    return {
        **monitor,
        "seeded_rubber_stampers": len(seeded),
        "detected_seeded_rubber_stampers": len(seeded & alerted),
        "non_seeded_reviewers": len(monitor["reviewers"]) - len(seeded),
        "false_alerts": len(alerted - seeded),
        "acceptance_passed": seeded <= alerted and not (alerted - seeded),
    }
