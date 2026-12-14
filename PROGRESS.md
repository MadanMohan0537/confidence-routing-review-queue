# AI PM Project Lab rotation

| Date | Repository | Increment | Evidence | Next repository |
|---|---|---|---|---|
| 2026-12-14 | QueueCal | Business-owned cost uncertainty bands with relative-regret intersection and explicit unstable outcome | 49 tests; 9 scenarios; optima split across 0.45/0.85; no threshold survives 15% ceiling; no recommendation emitted | ControlLedger |
| 2026-10-27 | QueueCal | Correlated subtotal/tax/total review with workload accounting | 26 tests; 4/4 seeded errors caught; 3 added field reviews per additional error; 0 false-positive group flags | ControlLedger |
| 2026-11-12 | QueueCal | Delayed-label audit with stable joins, observation denominators, fail-closed empty windows, and threshold regret | 35 tests; day 1 exposes 0/81 errors and $1,485 regret; day 7 recovers 81/81 errors; day 14 zero-regret control | ControlLedger |
| 2026-11-28 | QueueCal | Blinded known-bad reviewer controls with evidence gating, false-alert bound, pseudonymous denominators, and advisory-only alerts | 43 tests; 24 controls; seeded rubber-stamper detected 1/1; 0/2 non-seeded alerts | ControlLedger |

## Next QueueCal increment

Implement rule attribution and correction capture, followed by compound receipt arithmetic.
