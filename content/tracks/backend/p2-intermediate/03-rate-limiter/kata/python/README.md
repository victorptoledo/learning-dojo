# Rate Limiter (Python)

A **token bucket** holds up to `capacity` tokens and **starts full**. It refills continuously:
so many tokens per period (5 per second means one token every 200 ms, so after 500 ms you have
2.5 more). Each request takes one token; with no token, the request is refused (an API answers
`429 Too Many Requests` with `Retry-After`). The capacity allows short bursts; the refill rate
is the sustained limit.

## `TokenBucket(capacity, refill_tokens, refill_period, now)`

- Rejects a capacity, refill or period that is not positive (`ValueError`).
- `try_acquire(tokens=1)`: takes the tokens if **all** of them are there, otherwise takes
  **nothing**.
- `available()`: whole tokens now (2.5 → 2). Never more than `capacity`, however long it
  waited.
- `retry_after()`: how long until one token is available, `timedelta(0)` if one already is.
  Exact: an empty 5-per-second bucket answers exactly 200 ms, and 50 ms after 150 ms more.
- `now` gives the time in nanoseconds, as `time.monotonic_ns` does: a clock that never goes
  back, unlike the time of day. Every method is **thread-safe**.

## `RateLimiter(capacity, refill_tokens, refill_period, now)`

- One bucket **per client** id, created on first use.
- `check(client)` returns a `Decision`: whether the request is allowed, the whole tokens that
  remain **after** it, and how long to wait (zero when allowed).
- 1000 concurrent checks on a bucket of 100 must allow **exactly** 100.

> Tip: floating-point numbers drift (`0.1 + 0.2`). Keep the arithmetic exact by counting in
> "nanoseconds of refill": one token is worth as many units as the period has nanoseconds, and
> every elapsed nanosecond adds as many units as the refill has tokens. Then the whole tokens
> are `units / period`, and the wait is `(period - units) / refill`, both in whole numbers, the
> second one **rounded up**. A `timedelta` holds microseconds, and dividing two of them with
> `//` gives a whole number. Python's integers never overflow.
