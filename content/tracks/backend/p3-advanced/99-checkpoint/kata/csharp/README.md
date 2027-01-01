# Checkpoint 3: A Hardened Statements API (C#)

A bank's statements API is going from one instance to many, behind a load balancer. Before it
scales, it has to be safe, it has to survive its slowest dependency, and the team has to know
when it is hurting users. The database, the views, the errors and their problem details, the
rates service (`FakeRates`), the retry policy and the circuit breaker from the Resilient Client
kata, and `Wiring.cs`, which connects everything, are written. You write

- `AccountService`, `ResilientRates`, `SloTracker`, `SloMiddleware` and the endpoints in
  `StatementsApi`;
- and you fix `EntrySearch`.

The gateway authenticates the caller and passes the user in the `X-User` header. Without it,
the API answers `401`: a parameter `Caller caller` does that.

## 1. API security

| Request | Answer |
| --- | --- |
| `GET /accounts/{id}` | `200`, an `AccountView` |
| `PATCH /accounts/{id}` `{"nickname": "..."}` | `200`, the updated `AccountView` |
| `GET /accounts/{id}/entries?q=&sort=-bookedOn&size=20` | `200`, a list of `EntryView` |
| `GET /accounts/{id}/balance?in=EUR` | `200`, a `BalanceView` (part 2) |

- **Object-level authorization (BOLA).** Every endpoint checks that the account belongs to the
  caller. Someone else's account gets `StatementsException.AccountNotFound()`, the **same 404**
  as an id that does not exist, so the answer reveals nothing. Check before doing any other
  work.
- **Mass assignment.** `PATCH` reads an `AccountUpdate` (not blank, at most 40 characters, else
  `400`: `Validated()`), never an `Account`. Fields such as `owner`, `balanceCents` or
  `overdraftLimitCents` in the body change nothing.
- **Excessive data.** Return `AccountView`, which has no owner and no overdraft limit.
- **Injection.** `EntrySearch` builds its SQL by concatenation. Keep the SQL, and:
  - `sort` is one of `bookedOn`, `-bookedOn` (the default), `amount` and `-amount`, mapped to a
    fixed `order by` (ties by id). Anything else is a `400` (`StatementsException.BadRequest`).
    A column name cannot be a bound parameter, so the allow-list is the only defence.
  - `q` (optional) finds the entries whose description contains it, ignoring case. Bind it as a
    parameter. A `%` or `_` in `q` is a character to find, not a wildcard: escape it and add
    `escape '\'` to the `like`.
- **Resource consumption.** `size` is from 1 to 100, else `400`.

## 2. Resilience: `ResilientRates.RateAsync(from, to)`

`GET /accounts/{id}/balance?in=EUR` converts the balance with a rate from the rates service:
the balance in cents × the rate, rounded half-even to whole cents. Rates are `decimal`, never
`double`. The same currency needs no rate (1).

- Call the service **through the breaker**, up to `retry.MaxAttempts` times, and sleep
  `retry.DelayBefore(attempt)` (with the injected `sleep`) before every attempt after the
  first.
- Only a `TransientException` is retried. An `UnknownCurrencyException` goes straight out (it
  becomes a `400`). A `CircuitOpenException` ends the attempts at once: retrying an open
  circuit only adds load.
- After a success, save the rate in the database with the key `"USD:EUR"`. With several
  instances behind a load balancer, a field in one of them would help only the requests that
  reach it; the database is shared by all of them.
- When the service cannot answer (retries used up, or the circuit open), use the saved rate and
  mark the quote `stale`. With no saved rate, answer
  `StatementsException.RatesUnavailable(...)` with the breaker's open duration: `503` with
  `Retry-After: 30`.

## 3. SRE: the service level objective

The SLI is the share of good requests to `/accounts...`; the SLO is 99% over a sliding hour.

- `SloMiddleware` records every request whose path starts with `/accounts`: **good** if the
  status is below 500, **bad** if it is a 5xx or an exception escaped. A `4xx` is the client's
  mistake and does not burn the budget. `/slo` itself is not counted.
- `SloTracker.Report()` looks only at the requests recorded in the last hour (strictly after
  now minus one hour, by the injected clock):
  - availability = good / total;
  - burn rate = (bad / total) / (1 − objective): 1 means the budget lasts exactly the hour;
  - budget remaining = 1 − burn rate (negative once it is overspent);
  - paging = burn rate ≥ 14.4.

  With no requests in the window, the report is `0, 0, 1.0, 0.0, 1.0, false`.
- `GET /slo` (written) returns the report.

> Tip: one private `Owned(user, id)` that finds the account and compares the owner serves every
> endpoint, and a dictionary from `sort` to `order by` is the allow-list. Mind the order of the
> middleware: inside `UseExceptionHandler`, a 404 is still an exception; outside, it is a
> status.
