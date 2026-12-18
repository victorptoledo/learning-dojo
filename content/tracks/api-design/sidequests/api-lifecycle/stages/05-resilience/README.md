Write `CircuitBreaker` and `LoadShedder`.

**`CircuitBreaker(window, failureRate, minimumCalls, openSeconds, trials)`**, times in seconds:

| Method | Does |
| --- | --- |
| `state(now)` | `CLOSED`, `OPEN`, or `HALF_OPEN` once `openSeconds` have passed since it opened |
| `allow(now)` | closed: yes; open: no; half-open: yes for the first `trials` calls, then no |
| `record(success, now)` | the outcome of a call that was allowed |

Closed, it keeps the last `window` outcomes; with at least `minimumCalls` of them and a share of
failures at or above `failureRate`, it opens. Half-open, a failure opens it again (from `now`);
`trials` successes close it with an empty window. Outcomes recorded while open are ignored.

**`LoadShedder(capacity)`** (at least 1, else `IllegalArgumentException`): `limit(priority)` is
`capacity` for `CRITICAL`, `capacity × 9 / 10` for `DEFAULT` and `capacity / 2` for `SHEDDABLE`
(integer division). `admit(priority)` returns `null` and counts the request in flight while
fewer than its limit are in flight; otherwise a `503` with `Retry-After` (`30` for sheddable
work, `5` otherwise), `Content-Type: application/problem+json` and the body
`{"type":"about:blank","title":"Service Unavailable","status":503,"detail":"Overloaded: <priority in lower case> requests are being shed"}`.
`release()` ends a request (`IllegalStateException` with none in flight); `inFlight()` counts them.
