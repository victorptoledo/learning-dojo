# Capacity Estimator (C#)

Write the arithmetic every design review starts with. All methods are `static`, and every
result that is a count is **rounded up**: you cannot buy 6.2 servers.

## `Estimates`

| Method | Returns |
| --- | --- |
| `RequestsPerSecond(dailyUsers, requestsPerUserPerDay)` | average requests per second over a 86,400-second day, rounded up |
| `Peak(average, factor)` | `average × factor`, rounded up (`factor` at least 1) |
| `StorageBytes(itemsPerDay, bytesPerItem, days, replicas)` | total bytes stored, every copy counted |
| `ServersNeeded(peakRps, rpsPerServer, maxUtilizationPercent)` | servers so that none runs above the utilization at peak, **plus one spare** (N+1) |
| `InFlight(rps, latency)` | Little's law: requests in flight = throughput × latency (a `TimeSpan`), rounded up |

- Negative counts or latencies, a factor below 1, a server capacity below 1 or a utilization
  outside 1–100 throw `ArgumentException` (or a subclass, such as
  `ArgumentOutOfRangeException`).
- `StorageBytes` must not overflow silently: multiply inside `checked` (it throws
  `OverflowException`).

## `Availability`

| Method | Returns |
| --- | --- |
| `Serial(params double[] parts)` | the availability when **all** parts are needed (multiply) |
| `Parallel(each, copies)` | the availability when **any one** copy is enough: `1 − (1 − each)^copies` |
| `DowntimePerYear(availability)` | `TimeSpan` of downtime in a 365-day year, rounded to whole seconds |

Availabilities are fractions between 0 and 1 (`0.999`, not `99.9`); anything else, no parts at
all, or fewer than one copy throws `ArgumentException`.

Examples: `RequestsPerSecond(10_000_000, 20)` is `2315`; `ServersNeeded(7000, 1000, 70)` is
`11` (10 to stay under 70 %, plus a spare); `DowntimePerYear(0.999)` is 8 h 45 min 36 s.

> Tip: for non-negative longs, `(a + b - 1) / b` rounds a division up. For `InFlight`, work in
> ticks: `latency.Ticks` against `TimeSpan.TicksPerSecond`.
