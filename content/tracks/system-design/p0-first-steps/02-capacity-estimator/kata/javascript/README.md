# Capacity Estimator (TypeScript)

Write the arithmetic every design review starts with. `estimates.ts` and `availability.ts`
export plain functions, and every result that is a count is **rounded up**: you cannot buy 6.2
servers.

## `estimates.ts`

| Method | Returns |
| --- | --- |
| `requestsPerSecond(dailyUsers, requestsPerUserPerDay)` | average requests per second over a 86,400-second day, rounded up |
| `peak(average, factor)` | `average × factor`, rounded up (`factor` at least 1) |
| `storageBytes(itemsPerDay, bytesPerItem, days, replicas)` | total bytes stored, every copy counted |
| `serversNeeded(peakRps, rpsPerServer, maxUtilizationPercent)` | servers so that none runs above the utilization at peak, **plus one spare** (N+1) |
| `inFlight(rps, latencyMs)` | Little's law: requests in flight = throughput × latency (whole milliseconds), rounded up |

- Negative counts or latencies, a factor below 1, a server capacity below 1 or a utilization
  outside 1–100 throw `RangeError`.
- `storageBytes` must not lose digits silently: a total above `Number.MAX_SAFE_INTEGER` throws
  `RangeError`.

## `availability.ts`

| Method | Returns |
| --- | --- |
| `serial(...parts)` | the availability when **all** parts are needed (multiply) |
| `parallel(each, copies)` | the availability when **any one** copy is enough: `1 − (1 − each)^copies` |
| `downtimePerYear(availability)` | the seconds of downtime in a 365-day year, rounded to whole seconds |

Availabilities are fractions between 0 and 1 (`0.999`, not `99.9`); anything else, no parts at
all, or fewer than one copy throws `RangeError`.

Examples: `requestsPerSecond(10_000_000, 20)` is `2315`; `serversNeeded(7000, 1000, 70)` is
`11` (10 to stay under 70 %, plus a spare); `downtimePerYear(0.999)` is `31536` (8 h 45 min 36
s).

> Tip: `Math.ceil(a / b)` rounds a division up. Multiply before you divide: `7000 * 1000 * 0.7`
> is not a whole number in floating point, `7000 * 100 / (1000 * 70)` is.
