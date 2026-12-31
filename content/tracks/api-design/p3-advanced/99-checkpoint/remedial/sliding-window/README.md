# The Sliding Window

Practice for *Checkpoint 3*. "100 requests per minute", counted from second 0 to 59, has a hole: 100 requests at 12:00:59 and 100 more at 12:01:00 are 200 in two seconds. A **sliding window** always looks at the last 60 seconds. Write `Limiter(int limit, Duration window, Clock clock)`.

`Answer check(String client)` returns the status and the headers:

- `200` when the client had fewer than `limit` allowed requests in the window that ends now. This one counts from now on. A request leaves the window **exactly** `window` after it came.
- `429` otherwise. A refused request does **not** count: who waits as long as you say must get in.

| Header | Value |
| --- | --- |
| `ratelimit-limit` | the limit |
| `ratelimit-remaining` | how many more would be allowed right now, after this one |
| `ratelimit-reset` | the seconds until the oldest counted request leaves the window |
| `retry-after` | only with `429`, the same number as `ratelimit-reset` |

Seconds are whole numbers, rounded **up**: with 0.2 seconds to wait, `0` would send the client back too early. With a limit of 0 every answer is a `429`, and the wait is the whole window.

`int clients()` says how many clients the limiter remembers. A client whose last request left the window must not stay in memory forever: `cleanUp()` removes such clients.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
