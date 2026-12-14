# QueueCal

[![CI](https://github.com/MadanMohan0537/confidence-routing-review-queue/actions/workflows/ci.yml/badge.svg)](https://github.com/MadanMohan0537/confidence-routing-review-queue/actions/workflows/ci.yml)

QueueCal converts model confidence into an operations decision. It calibrates receipt-field scores, sweeps automation thresholds, prices auto-approved errors and human review, then tests whether the resulting review queue can actually meet its SLA during a traffic surge.

> **Project Lab traceability:** catalog Project 08, originally “Confidence Routing and Threshold Economics.” QueueCal is the product name; this metadata prevents the renamed idea from being built twice.

## Why it exists

Teams often choose a confidence threshold by feel. A higher threshold reduces automated errors but increases reviews; a threshold that is economically attractive in aggregate can still collapse the queue during a surge. QueueCal makes the cost table, capacity assumptions, and failure denominators visible.

## Implemented scope

- Deterministic synthetic receipt fields with confidence, truth labels, error costs, arrivals, service times, and priorities.
- Histogram calibration and expected calibration error.
- Threshold sweep with automation rate, auto-approved errors, expected error cost, reviewer hours, and combined cost.
- Priority review-queue preview.
- Deterministic multi-reviewer queue simulation with SLA breaches, maximum wait, and utilization.
- Markdown and JSON reports.
- **P1 capacity-aware routing:** choose a candidate threshold under a queue-breach constraint and compare it with the economic-only baseline during a three-times traffic surge.
- Service-time sensitivity at 0.75×, 1×, and 1.5×.
- **P2 correlated-field review:** apply a subtotal + tax = total consistency rule, route the complete amount group on failure, and report extra field reviews per additional error caught.
- **Delayed-label audit:** join corrections by stable decision ID, expose correction-window and error-observation denominators, and compute the full-truth cost regret of a threshold selected from partial labels.
- **Reviewer behavior monitor:** interleave blinded known-bad controls, require eight controls before an advisory alert, publish pseudonymous reviewer denominators, and enforce a predeclared false-alert bound.
- **Cost uncertainty bands:** sweep business-owned error-cost multipliers and reviewer-hour costs, intersect thresholds within a declared regret ceiling, and withhold a recommendation when that robust region is empty.

Real OCR/VLM extraction, a hosted review console, per-field optimization, authentication, and production workflow integration are planned—not implemented.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
queuecal --json queuecal-report.json --markdown queuecal-report.md
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

No API key, model download, network request, paid service, or private data is required.

## Workflow

```mermaid
flowchart TD
    A[Field predictions and labels] --> B[Confidence calibration]
    B --> C[Threshold cost sweep]
    C --> D[Review queue]
    D --> E[Capacity and SLA simulation]
    E --> F[Correlated-field check]
    F --> G[Delayed-label audit]
    G --> H[Reviewer behavior monitor]
    H --> I[Cost uncertainty bands]
    I --> J[Decision report]
```

## P1 experiment

The frozen experiment first selects the lowest-cost threshold on normal traffic. It then triples the arrival rate while keeping the predictions fixed and compares that threshold with capacity-aware choices constrained to at most five-percent simulated SLA breaches. The report records review denominator, breach count and rate, wait, utilization, total cost, and a service-time sensitivity sweep.

Acceptance is deliberately modest: capacity-aware routing must reduce the breach count when the economic-only threshold overloads the queue, while exposing any added error cost. If every candidate violates the SLA, QueueCal selects the least-bad breach rate and labels the scenario infeasible. This validates simulator behavior, not production performance.

## P2 experiment

The frozen amount fixture contains 12 receipts and four deliberately inconsistent
subtotal/tax/total groups. Each seeded bad total has high confidence, so an
independent 0.80 threshold misses it. QueueCal applies an absolute-tolerance
arithmetic rule and routes all three related fields when the rule fails.

The predeclared acceptance test requires all four seeded errors to be caught,
zero false-positive document flags, and no more than three added field reviews
per additional caught error. The report preserves both the benefit and the
workload denominator; it does not treat more routing as free.

## Delayed-label experiment

The frozen 180-decision fixture assigns every row a stable `item:field` ID and
an immutable correction delay. Routine QA reveals 26 correct decisions after
one day but none of the 81 errors. Selecting a threshold from that visible set
chooses 0.45 instead of the eventual 0.85 optimum and incurs $1,485 of
full-truth regret. By day seven, 107/180 labels and all 81 errors are visible;
the selected threshold matches the oracle and regret falls to zero. Day 14
provides the complete 180/180 control.

These are deliberately selective synthetic delays, not an estimate of real
error discovery. The audit demonstrates how to expose label-window risk and
fail closed when no labels are available; it does not correct selection bias.

## Reviewer behavior experiment

The frozen fixture interleaves 24 known-bad controls among 24 ordinary cases
without marking control status in decision IDs. Each of three pseudonymous
reviewers receives eight controls. One seeded rubber-stamper approves all eight;
one non-seeded reviewer misses one; the other misses none. The monitor detects
the seeded reviewer 1/1 with 0/2 false alerts. An alert requires at least eight
controls, a 75% control-miss rate, and a binomial false-alert probability below
0.05% under the declared independent 5% honest-miss assumption.

This is a deterministic workflow check, not a measured reviewer-performance
claim. Alerts are advisory only: ambiguous controls, fatigue, training gaps,
and violated independence assumptions can all invalidate the signal. Reports
omit individual decisions and use pseudonymous reviewer keys.

## Cost uncertainty experiment

The frozen audit crosses three error-cost multipliers (`0.1×`, `1×`, `2×`)
with three reviewer-hour costs (`$15`, `$60`, `$100`) for nine scenarios. A
threshold belongs to the robust region only when its cost is within 15% of the
scenario optimum in every scenario. The optimum changes between `0.45` and
`0.85`; the robust intersection is empty, so the report returns `unstable` and
no recommended threshold. The diagnostic minimax threshold is `0.85`, but its
81.6% worst-case regret exceeds the ceiling and is explicitly not promoted.

These bounded costs are business assumptions, not statistical intervals. The
result demonstrates honest sensitivity reporting on synthetic data; it does
not identify the correct production costs or a safe policy.

## Design choices

- A global threshold is shipped first because it is easier to explain; per-field thresholds remain planned.
- Error costs are business-owned inputs instead of hidden model constants.
- Calibration is reported before routing because raw confidence is not probability.
- Capacity is evaluated under surge conditions rather than average demand.
- Synthetic fixtures make the workflow reproducible but prevent claims about real extraction accuracy.
- Arithmetic consistency is a deterministic signal, not proof of which field is wrong; the whole group stays in human review.
- Partial-label economics are always evaluated against eventual fixture truth so missing corrections cannot be reported as safety.
- Reviewer monitoring is gated by minimum evidence and a declared statistical assumption; it never triggers an automatic employment or access decision.
- An empty robust cost region withholds a recommendation; the least-regret threshold remains diagnostic rather than a silent fallback.

See [the method and limitations](docs/METHOD.md), [synthetic-data provenance](data/README.md), and [the rigorous feature backlog](docs/BACKLOG.md).

## Repository structure

```text
queuecal/         calibration, economics, cost uncertainty, queue simulation, delayed-label and reviewer audits, reporting
tests/            deterministic unit and experiment tests
data/             synthetic-data provenance
docs/             methods, limitations, and evidence-driven backlog
.github/           CI across Python 3.11–3.13
```

## License

MIT

