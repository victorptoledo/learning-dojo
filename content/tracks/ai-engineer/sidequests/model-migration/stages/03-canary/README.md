Now send real users to the candidate, a few at a time.

| Name | Does |
| --- | --- |
| `bucket(user_id)` | the first 8 hex digits of the SHA-256 of the id, as a number, modulo 100: a user always lands in the same bucket |
| `p95(values)` | nearest-rank 95th percentile (the value at position `ceil(0.95 × n)` of the sorted values); `None` for none |
| `Canary(steps=(1, 5, 25, 50, 100), min_requests=100, max_error_rate=0.02, max_latency_ratio=1.2)` | |
| `.percent` | the current step's percentage; 0 after a rollback |
| `.route(user_id)` | `"candidate"` when `bucket(user_id) < percent`, else `"primary"` |
| `.record(arm, ok, latency_ms)` | stores one request's outcome in `.metrics[arm]` (`{"primary": [...], "candidate": [...]}`) |
| `.evaluate()` | decides, see below, and returns `"wait"`, `"advance"`, `"done"` or `"rollback"` |
| `.state`, `.history` | `"running"`, `"done"` or `"rolled_back"`; the list of `("advance", new percent)`, `("done", 100)` and `("rollback", percent)` |

`evaluate()`, in order:

1. Not running: return the state (`"done"` or `"rolled_back"`) and do nothing.
2. No candidate requests yet: `"wait"`.
3. Roll back **at once**, whatever the count, when the candidate's error rate is above
   `max_error_rate`, or when the p95 latency of its successful requests is above
   `max_latency_ratio` × the primary's (when both have successful requests).
4. Fewer than `min_requests` candidate requests: `"wait"`.
5. At the last step: `"done"`. Otherwise move to the next step, clear the metrics (each step
   is judged on its own traffic) and return `"advance"`.
