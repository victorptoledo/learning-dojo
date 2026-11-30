Write `Deadline`: the time a request may still take. When a call to a dependency has a fixed
2 second timeout but the user gave up after 800 ms, the call keeps working for nobody.

| Method | Does |
|---|---|
| `after(clock, budget)` | a deadline `budget` from now, capped at 30 seconds (`MAX_BUDGET`); a `null`, zero or negative budget is an `IllegalArgumentException` |
| `fromHeader(clock, value)` | reads the `X-Request-Timeout` header: whole milliseconds, ASCII digits only after trimming spaces. Anything else (`null`, empty, `0`, a sign, a decimal, a unit) means the default 5 seconds (`DEFAULT_BUDGET`); more than 30 seconds, however many digits, means 30 seconds |
| `remaining()` | the time left, never negative |
| `expired()` | `remaining()` is zero |
| `forCall(callTimeout)` | the timeout for one downstream call: the smaller of `callTimeout` and the time left minus a 20 ms margin (`MARGIN`, for the answer to travel back). Below 10 ms (`MIN_CALL`) the call is not worth making: `Rejected` with `deadline exceeded` |
| `toHeader()` | the header to send downstream: the whole milliseconds left, rounded down; when that is 0, `Rejected` with `deadline exceeded` |

> [!TIP]
> Keep the instant the deadline ends, not the budget: every answer is then one subtraction
> from `clock.instant()`.
