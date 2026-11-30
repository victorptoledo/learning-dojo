Retries turn an outage into a bigger one: every caller that retries three times sends four
times the traffic to a service that is already failing. Write `RetryBudget` (its starter is
added for you): retries are allowed only as a share of recent traffic.

| Method | Does |
|---|---|
| `request()` | records a first attempt |
| `tryRetry()` | `true`, and records the retry, when counting it the retries of the window stay within 10% of the first attempts of the window (`PERCENT`), or fewer than 3 retries (`MIN_RETRIES`) were made in the window; `false` otherwise, and a refused retry is not recorded |
| `tryRetry(deadline, callTimeout)` | `false` without spending the budget when `deadline.forCall(callTimeout)` would refuse the call; otherwise `tryRetry()` |

The window is the last 10 seconds (`WINDOW`): something recorded at `t` counts while the clock
is before `t + 10 s`. With 100 first attempts in the window, 10 retries are allowed; with 50, 5;
with none, 3, so a quiet service can still retry.

> [!TIP]
> Compare in integers: `(retries + 1) * 100 <= requests * PERCENT`.
