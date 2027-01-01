# Rate Limiter (TypeScript)

A **token bucket** holds up to `capacity` tokens and **starts full**. It refills continuously:
so many tokens per period (5 per second means one token every 200 ms, so after 500 ms you have
2.5 more). Each request takes one token; with no token, the request is refused (an API answers
`429 Too Many Requests` with `Retry-After`). The capacity allows short bursts; the refill rate
is the sustained limit.

## `new TokenBucket(capacity, refillTokens, periodMs, now)`

- Rejects a capacity, refill or period that is not positive (`RangeError`).
- `tryAcquire(tokens = 1)`: takes the tokens if **all** of them are there, otherwise takes
  **nothing**.
- `available()`: whole tokens now (2.5 → 2). Never more than `capacity`, however long it
  waited.
- `retryAfterMs()`: how long until one token is available, 0 if one already is. Exact: an empty
  5-per-second bucket answers exactly 200 ms, and 50 ms after 150 ms more.
- `now` gives the time in nanoseconds as a `bigint`, as `process.hrtime.bigint` does: a clock
  that never goes back, unlike the time of day.

## `new RateLimiter(capacity, refillTokens, periodMs, now)`

- One bucket **per client** id, created on first use.
- `check(client)` returns a `Decision`: whether the request is allowed, the whole tokens that
  remain **after** it, and how long to wait (zero when allowed).
- 1000 concurrent checks on a bucket of 100 must allow **exactly** 100. JavaScript runs one
  function at a time, so this holds as long as a check is one synchronous step, without an
  `await` between reading and storing.

> Tip: floating-point numbers drift (`0.1 + 0.2`). Keep the arithmetic exact by counting in
> "nanoseconds of refill": one token is worth as many units as the period has nanoseconds, and
> every elapsed nanosecond adds as many units as the refill has tokens. Then the whole tokens
> are `units / period`, and the wait is `(period - units) / refill`, both in whole numbers, the
> second one **rounded up**. Use `bigint` for the units: a day in nanoseconds times a few
> tokens is already more than a `number` can hold exactly.
