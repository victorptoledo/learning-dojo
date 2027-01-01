# Rate Limiter (C#)

A **token bucket** holds up to `capacity` tokens and **starts full**. It refills continuously:
so many tokens per period (5 per second means one token every 200 ms, so after 500 ms you have
2.5 more). Each request takes one token; with no token, the request is refused (an API answers
`429 Too Many Requests` with `Retry-After`). The capacity allows short bursts; the refill rate
is the sustained limit.

## `new TokenBucket(capacity, refillTokens, refillPeriod, clock)`

- Rejects a capacity, refill or period that is not positive (`ArgumentOutOfRangeException`).
- `TryAcquire(tokens = 1)`: takes the tokens if **all** of them are there, otherwise takes
  **nothing**.
- `Available()`: whole tokens now (2.5 → 2). Never more than `capacity`, however long it
  waited.
- `RetryAfter()`: how long until one token is available, `TimeSpan.Zero` if one already is.
  Exact: an empty 5-per-second bucket answers exactly 200 ms, and 50 ms after 150 ms more.
- Every method reads the time from the `TimeProvider`: `GetTimestamp()` never goes back, unlike
  the time of day, and `GetElapsedTime(start, end)` is the time between two of them. Every
  method is **thread-safe**.

## `new RateLimiter(capacity, refillTokens, refillPeriod, clock)`

- One bucket **per client** id, created on first use.
- `Check(client)` returns a `Decision`: whether the request is allowed, the whole tokens that
  remain **after** it, and how long to wait (zero when allowed).
- 1000 concurrent checks on a bucket of 100 must allow **exactly** 100.

> Tip: floating-point numbers drift (`0.1 + 0.2`). Keep the arithmetic exact by counting in
> "ticks of refill": one token is worth as many units as the period has ticks (100 ns), and
> every elapsed tick adds as many units as the refill has tokens. Then the whole tokens are
> `units / period`, and the wait is `(period - units) / refill`, both in whole numbers, the
> second one **rounded up**. `checked(...)` refuses a capacity whose units overflow a `long`,
> and after a long pause the added units would overflow too: compare the elapsed time with "how
> long until full" before multiplying.
