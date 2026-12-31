# Who Still Calls?

Practice for the *Final Exam*. The old version 1 of your API costs money, and nobody dares to switch it off. The access log can answer the question. Write `Sunset`.

A `Call` has `client`, `path`, `status` and `at` (an `Instant`). The version is the first part of the path: `/v1/orders/7`.

**`List<Usage> usage(List<Call> calls, int version)`** has one `Usage(client, calls, lastCall)` for each client that still uses this version: the one with the most calls first, the same number by name.

- `/v1` and `/v1/…` are version 1. `/v10/orders` and `/v1beta/orders` are **not**.
- Calls with the status 401, 403 or 404 do not count: that is somebody who only tries doors. 410 counts: this client got our "gone" and still did not move.

**`Plan plan(List<Call> calls, int version, Instant today, int quietDays)`** decides what to do:

| `Plan.step` | When | `Plan.clients` |
| --- | --- | --- |
| `SWITCH_OFF` | the last counted call is at least `quietDays` old, or there was none | empty |
| `BROWN_OUT` | every client that called in the last `quietDays` **also** used a newer version in this time: it can move. Switch the old one off for an hour and see | those clients |
| `CALL_THEM` | some clients used only the old version or older ones in this time | only those clients |

A day has 24 hours here. The names are sorted. Calls to a newer version count by the same rule for the status.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
