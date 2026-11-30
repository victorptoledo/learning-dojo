Write `RetryingClient.send(request)`: send through the wrapped transport, at most 4 attempts
(`MAX_ATTEMPTS`).

**What may be retried.** `GET`, `HEAD`, `PUT`, `DELETE` and `OPTIONS` are idempotent by
definition; any other method only when the request carries an `Idempotency-Key` header. A
request that may not be retried is sent once and its answer (or exception) returned as it is.

**When to retry.**

| Outcome | Retried |
|---|---|
| `429`, `502`, `503`, `504` | yes |
| `409` on a request with an `Idempotency-Key` (the server is still running the first try) | yes |
| an `UncheckedIOException` from the transport | yes |
| anything else, `500` included | no: returned at once |

After the last attempt, return its response or rethrow its exception.

**How long to wait** before each retry, through the `Sleeper` (never `Thread.sleep`):

| Case | Wait |
|---|---|
| the response has `Retry-After` in whole seconds (`7`) | that many seconds |
| `Retry-After` is an HTTP date (`Tue, 15 Sep 2026 10:00:30 GMT`) | from the clock's now until then, zero if it is past |
| the server asks for more than 60 seconds (`MAX_RETRY_AFTER`) | do not wait: return that response |
| no `Retry-After`, or one you cannot read, or a network failure | full jitter: `random.nextLong(cap + 1)` milliseconds, where `cap` is 200 ms (`BASE_DELAY`) doubled for each retry before (200, 400, 800, ...), at most 10 s (`MAX_BACKOFF`) |

> [!TIP]
> `DateTimeFormatter.RFC_1123_DATE_TIME` reads HTTP dates. Full jitter spreads the retries of
> many clients that failed at the same moment, instead of sending them back together.
