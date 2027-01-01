# Capacity Estimator (Python)

Write the arithmetic every design review starts with. `estimates.py` and `availability.py` hold
plain functions, and every result that is a count is **rounded up**: you cannot buy 6.2
servers.

## `estimates.py`

| Method | Returns |
| --- | --- |
| `requests_per_second(daily_users, requests_per_user_per_day)` | average requests per second over a 86,400-second day, rounded up |
| `peak(average, factor)` | `average × factor`, rounded up (`factor` at least 1) |
| `storage_bytes(items_per_day, bytes_per_item, days, replicas)` | total bytes stored, every copy counted |
| `servers_needed(peak_rps, rps_per_server, max_utilization_percent)` | servers so that none runs above the utilization at peak, **plus one spare** (N+1) |
| `in_flight(rps, latency)` | Little's law: requests in flight = throughput × latency (a `timedelta`), rounded up |

- Negative counts or latencies, a factor below 1, a server capacity below 1 or a utilization
  outside 1–100 raise `ValueError`.
- Keep the counts exact: use integer arithmetic, because a `float` loses digits above 2^53.

## `availability.py`

| Method | Returns |
| --- | --- |
| `serial(*parts)` | the availability when **all** parts are needed (multiply) |
| `parallel(each, copies)` | the availability when **any one** copy is enough: `1 − (1 − each)^copies` |
| `downtime_per_year(availability)` | the downtime as a `timedelta` in a 365-day year, rounded to whole seconds |

Availabilities are fractions between 0 and 1 (`0.999`, not `99.9`); anything else, no parts at
all, or fewer than one copy raises `ValueError`.

Examples: `requests_per_second(10_000_000, 20)` is `2315`; `servers_needed(7000, 1000, 70)` is
`11` (10 to stay under 70 %, plus a spare); `downtime_per_year(0.999)` is 8 h 45 min 36 s.

> Tip: `-(-a // b)` rounds an integer division up. For `in_flight`, work in whole microseconds:
> `latency // timedelta(microseconds=1)` is an `int`.
