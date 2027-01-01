# Canary Judge (C#)

The checkout moves to a new service. Two pieces stand between the old world and the new one,
and you write both, without a framework. The records are given.

## 1. `CanaryJudge`: should the canary go further?

- `P99(latenciesMs)`: the 99th percentile by **nearest rank**: sort a copy (never reorder the
  list of the caller), take the value at rank `ceil(0.99 × n)` counting from 1. Without values,
  the answer is `0`.
- `Judge(baseline, canary, thresholds)` compares the canary with the baseline that ran **at the
  same time**, never with a fixed number:
  1. A `Window` whose errors are below 0 or above its requests is an `ArgumentException`.
  2. If either side saw fewer requests than the minimum: `Hold`, reason `"not enough traffic"`.
  3. If the canary's error rate exceeds the baseline's by more than the maximum increase
     (absolute, `0.01` is one point): reason `"error rate 6.10% vs 5.00%"` (two decimals,
     canary first).
  4. If the canary's p99 is above the baseline's p99 × (1 + the maximum latency increase):
     reason `"p99 latency 357 ms vs 297 ms"`.
  5. Any reason from 3 or 4 means `Rollback` with **all** the reasons in that order; none means
     `Promote` with no reasons.

## 2. `RolloutController`: the progressive rollout

- Built from the steps of the plan, such as `[1, 5, 25, 50, 100]`: they must increase strictly,
  lie between 1 and 100 and end at 100 (`ArgumentException` otherwise). Keep your own copy.
- `Percent` starts at 0. `Apply(verdict)` returns the new percentage: a promotion moves to the
  next step (and stays at 100), a hold stays, a rollback goes back to 0.
- After a rollback, a promotion throws an `InvalidOperationException` until `Reset()`: a
  release that was rolled back is not quietly promoted again. `Finished` is true at 100.

## 3. `LegacyOrders.Translate(record)`: the anti-corruption layer

The legacy system sends fixed-width records as a dictionary. The function turns one into the
new `Order`, and the legacy formats stop there:

| Field | Legacy format | New model |
|---|---|---|
| `ORD_ID` | padded with spaces | the id, stripped, not blank |
| `CUST_NM` | padded with spaces | the customer, stripped, not blank |
| `STAT_CD` | `A`, `C`, `X` | open, closed, cancelled |
| `AMT` | exactly nine digits of cents, a trailing `-` for a refund (`000000500-`) | the total in cents (`-500`) |

A missing, blank or malformed field throws a `LegacyDataException` whose message names the
field.
