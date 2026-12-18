Write `Dispatcher(Sender)`. Time is in seconds, passed in.

| Method | Does |
| --- | --- |
| `enqueue(endpoint, event, now)` | queues a delivery, due at `now`; for a disabled endpoint it goes straight to the dead letters as `disabled` |
| `tick(now)` | attempts every queued delivery due at or before `now`, by due time, then by enqueue order |
| `attempts()`, `deadLetters()`, `pending()` | what happened, `"<url> <event id> <reason>"` lines, and how many are still queued |
| `disabled(url)` | whether the endpoint was switched off |

**An attempt** posts the event body with headers `Content-Type: application/json`,
`Webhook-Id: <event id>` and `Webhook-Signature: Signature.sign(secret, now, body)`, and is
recorded as an `Attempt` (attempt numbers from 1) with one outcome:

| Answer | Outcome | Then |
| --- | --- | --- |
| 2xx | `delivered` | done |
| 410 | `gone` | dead letter `gone`, and the endpoint is disabled at once |
| other 4xx except 408 and 429 | `rejected <status>` | dead letter with that reason: retrying will not help |
| 408, 429, 5xx | `failed <status>` | retry |
| `UncheckedIOException` | `network error` | retry |

**Retries** wait `RETRY_DELAYS` (60, 300, 1800, 7200 s) after attempts 1 to 4; after a failed
fifth attempt the delivery is dead-lettered as `exhausted`. A queued delivery whose endpoint
was disabled meanwhile is dead-lettered as `disabled` when it comes due, without a post.

**Switching off.** Every dead letter (except `disabled` ones) counts against its endpoint; a
`delivered` resets the count; `DISABLE_AFTER` (3) in a row disables the endpoint.
