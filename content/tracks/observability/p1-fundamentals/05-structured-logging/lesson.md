# Structured Logging: Events a Machine Can Search

```text
2026-12-01 10:02:11 ERROR Payment of 40.00 for order 8812 failed after 3 tries (acme said 402)
```

A person can read this line. Now find all payments above 100 that failed at `acme` yesterday. You
need a regular expression, and it breaks when someone rewords the sentence. The same fact as an
**event with fields**:

```json
{"ts":"2026-12-01T10:02:11.204Z","level":"error","service":"checkout","msg":"payment failed",
 "order_id":"8812","amount":40.0,"provider":"acme","provider_status":402,"attempts":3,
 "trace_id":"4bf92f3577b34da6a3ce929d0e0e4736"}
```

Now it is a query: `msg = "payment failed" and provider = "acme" and amount > 100`.

## Rules for a good event

- **The message is constant.** `"payment failed"`, with the details in fields. Then you can count it,
  group it and alert on it.
- **Names are shared.** If one service says `user_id`, another `userId` and a third `uid`, no query
  crosses them. Agree on a short schema, or adopt the OpenTelemetry semantic conventions.
- **Types are stable.** `duration_ms` is always a number. A store that indexed it as a number
  will reject or lose the event that says `"n/a"`.
- **Time is UTC in ISO 8601**, with milliseconds.
- **One event is one line** on standard output. Writing files, rotating and shipping them is the
  platform's job. An agent collects the output and adds the host, the pod and the version.

## Levels

| Level | Means | Example |
| --- | --- | --- |
| `error` | something failed and someone should look at it | a payment was lost |
| `warn` | it worked, but not as intended | succeeded on the third try |
| `info` | a business or lifecycle fact worth keeping | order placed, service started |
| `debug` | detail for developers, off in production | the SQL that was built |

If nobody would ever act on it, it is not an error. A customer typing a wrong password is `info`. A
log full of false errors trains the team to ignore the real one.

Log an exception **once**, where it is handled. A `catch`, log and rethrow in every layer turns one
failure into six.

## One wide event per request

The usual service writes ten lines per request: started, validated, loaded cart, called the bank and so on.
To learn anything you have to join them again. The alternative is to gather fields while the
request runs, and write **one wide event** at the end:

```json
{"msg":"request","route":"/pay","status":200,"duration_ms":812,"customer_tier":"gold",
 "cart_items":3,"provider":"acme","provider_ms":640,"retries":1,"cache":"miss",
 "version":"2026.12.1","region":"sa-east-1","trace_id":"4bf9..."}
```

You can slice it by any field, and by two at once ("gold customers on the new version"). This is
where high-cardinality values belong: unlike a metric, an event does not get more expensive
because `order_id` is unique.

## Context that follows the request

You should not have to pass `trace_id` to every function. Logging libraries can attach fields to the
current thread or task: MDC in Java, `contextvars` in Python, `AsyncLocalStorage` in Node.js, scopes
in .NET, `context.Context` in Go. Set them when the request comes in, and **clear them when it
ends**. A thread that goes back to the pool with old context will label the next customer's events
with the previous one's id.

## What must never be in a log

Logs are copied to more places and read by more people than your database. Keep out passwords,
tokens, cookies, `Authorization` headers, card numbers and personal data you do not need.

- **Allow, do not block.** Log the fields you chose, never a whole request or object.
- **Redact by key at the exit**, as a second line of defence: `password`, `token`, `authorization`.
- **Look at values too.** A URL can carry `?token=...`, and an error message can contain a whole
  connection string.
- Shorten or hash an identifier when you only need to compare it. A plain hash of a phone number
  can be reversed by trying them all, so use a keyed one (HMAC).

**Log injection:** if a user name contains a line feed and you write plain text, the user can forge
a log line. A JSON encoder escapes it. Never build JSON by joining strings.

## Volume

Logs are usually the largest part of a telemetry bill. Before you pay for more, delete: debug lines
in production, health checks, and "entering method". For events that repeat, keep all the failures
and a sample of the successes, and write the sampling rate in the event so counts can be
corrected. Questions about "how many" belong to a metric.

## Summary

- An event has a constant message, stable names and types, UTC time, one line, on stdout.
- Errors are for things someone should look at, logged once.
- One wide event per request answers more than ten narrow lines.
- Context is set at the start and cleared at the end; secrets are kept out by choosing fields.

## Further reading

- The Twelve-Factor App, "Logs": <https://12factor.net/logs>
- OpenTelemetry, "Logs data model": <https://opentelemetry.io/docs/specs/otel/logs/data-model/>
- OWASP, "Logging Cheat Sheet": <https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html>
- Stripe, "Fast and flexible observability with canonical log lines": <https://stripe.com/blog/canonical-log-lines>
