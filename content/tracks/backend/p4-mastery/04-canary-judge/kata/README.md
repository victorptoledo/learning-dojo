# Canary Judge

The checkout moves to a new service. Two pieces stand between the old world and the new one,
and you write both in plain Java.

## 1. `CanaryJudge`: should the canary go further?

- `p99(latenciesMs)`: the 99th percentile by **nearest rank**: sort a copy (never reorder the
  caller's array), take the value at rank `ceil(0.99 × n)` counting from 1. An empty array
  gives `0`.
- `judge(baseline, canary, thresholds)` compares the canary with the baseline that ran **at the
  same time**, never with a fixed number:
  1. A `Window` with `errors` below 0 or above `requests` is an `IllegalArgumentException`.
  2. If either side saw fewer than `minRequests` requests: `HOLD`, reason
     `"not enough traffic"`.
  3. If the canary's error rate exceeds the baseline's by more than `maxErrorRateIncrease`
     (absolute, `0.01` is one point): reason `"error rate 6.10% vs 5.00%"` (two decimals,
     canary first).
  4. If the canary's p99 is above `baseline p99 × (1 + maxLatencyIncrease)`: reason
     `"p99 latency 357 ms vs 297 ms"`.
  5. Any reason from 3 or 4 means `ROLLBACK` with **all** the reasons in that order;
     none means `PROMOTE` with an empty list.

## 2. `RolloutController`: the progressive rollout

- Built from the steps of the plan, such as `[1, 5, 25, 50, 100]`: they must increase
  strictly, lie between 1 and 100 and end at 100 (`IllegalArgumentException` otherwise). Keep
  your own copy.
- `percent()` starts at 0. `apply(verdict)` returns the new percentage: `PROMOTE` moves to the
  next step (and stays at 100), `HOLD` stays, `ROLLBACK` goes back to 0.
- After a rollback, `PROMOTE` throws `IllegalStateException` until `reset()`: a release that
  was rolled back is not quietly promoted again. `finished()` is true at 100.

## 3. `LegacyOrderTranslator`: the anti-corruption layer

The legacy system sends fixed-width records as a map. `translate` turns one into the new
`Order`, and the legacy formats stop there:

| Field | Legacy format | New model |
|---|---|---|
| `ORD_ID` | padded with spaces | `id`, stripped, not blank |
| `CUST_NM` | padded with spaces | `customer`, stripped, not blank |
| `STAT_CD` | `A`, `C`, `X` | `OPEN`, `CLOSED`, `CANCELLED` |
| `AMT` | exactly nine digits of cents, a trailing `-` for a refund (`000000500-`) | `totalCents` (`-500`) |

A missing, blank or malformed field throws `LegacyDataException` whose message names the
field.

There are 2 tests in `src/test/java/dojo/CanaryJudgeTest.java` and 14 hidden ones.
