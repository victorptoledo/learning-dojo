Real APIs fail and limit you. Wrap a `FetchPage` in two others that return a `FetchPage`, so
they stack in any order. Time comes from a `Clock` (`now()` and `sleep(ms, signal?)`), so the
tests run with a fake one and never wait.

**`HttpError(status, retryAfterMs?)`** is an `Error` with `name` `"HttpError"`, message
`HTTP 503`, and both fields.

**`withRetry(fetchPage, { attempts, baseMs, clock, retryable? })`** tries up to `attempts`
times in all. After a failure that `retryable` accepts (by default an `HttpError` with status
429 or 500 and above) it sleeps `baseMs`, then twice that, then four times..., or exactly
`retryAfterMs` when the server said so, and tries again. Any other error, or the last attempt's,
is rethrown as it is. The signal goes to the fetch and to the sleep, so an abort while waiting
rejects at once with the signal's reason.

**`rateLimited(fetchPage, { perSecond, burst = 1, clock })`** is a **token bucket**: it starts
with `burst` tokens and refills `perSecond` tokens a second, never above `burst`. Each call
takes one token, sleeping first until one is there. Calls made at the same time take their
turns in order: keep a promise chain so the second waits for the first.

Both check their options at once (`RangeError`). Finally `paginate` takes `signal` in its
options: it passes it to every fetch and calls `signal.throwIfAborted()` before each one.
