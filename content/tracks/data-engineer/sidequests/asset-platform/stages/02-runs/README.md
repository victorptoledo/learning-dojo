Run a plan.

| Name | Does |
| --- | --- |
| `run(platform, plan, execute, state, today, clock=0, max_retries=2, backoff=60)` | `(results, clock)` |
| `summarize(results)` | `{"success", "failed", "upstream_failed", "retries"}` counts; `retries` is the sum of `attempts - 1` |

`execute(asset, partition, attempt)` does the work: it returns `True` for success, and `False`
or an exception means the attempt failed (catch any `Exception`; ruff asks for `# noqa: BLE001`
to show it is deliberate).

**Running**, key by key in plan order:

- A key whose upstream keys include one that failed (or was skipped) in this run is skipped:
  status `upstream_failed`, 0 attempts. Other keys still run: one bad day does not block the
  others.
- Each attempt moves the clock on by 1. On success, `state[key]` becomes the clock and the
  status is `success`.
- After a failed attempt, if fewer than `max_retries` retries were used, wait
  `backoff × 2^(attempt−1)` (60, 120, 240, ...) on the clock and try again; otherwise the status
  is `failed`.

A result is `{"asset", "partition", "status", "attempts"}`. Since successes go into `state`, the
next `plan` holds exactly what is left: the failed keys and their downstream.
