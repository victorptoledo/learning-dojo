# Fast Enough?

Practice for *Watching a Worker*. A percentile answers "how slow?". Often the better question is "**how many** were fast enough?". With a histogram this is easy and exact, when one of its borders is your limit. The shop has the classic histogram `http_request_duration_seconds`, with the labels `job`, `instance`, `route` and the borders `0.1`, `0.3`, `1.2`,
`5` and `+Inf`. Fill in `speed.rules.yml`.

**Recording rules** in the group `speed-recordings`, over 5 minutes, only with the label `job`:

| Record | Value |
| --- | --- |
| `job:http_requests_fast:ratio_rate5m` | the part of the requests that needed at most 0.3 s |
| `job:http_requests_apdex:rate5m` | the *Apdex*: a request up to 0.3 s counts 1, up to 1.2 s counts one half, and slower ones count 0. Divide by all requests |
| `job:http_request_duration_seconds:mean5m` | the average duration |

Buckets are **cumulative**: the one for `1.2` has the fast requests in it, too. Think about what that means for the Apdex. Without any requests there must be **no** sample, and no `NaN`.

**The alert** in the group `speed-alerts`: `ShopTooSlow`, when the Apdex of `job="shop"` is below 0.7 for 10 minutes. It has `severity: page`, and the summary `the Apdex of the shop is 0.625`: the value, always with three digits. (`humanize` would make `625m` of it. Look for `printf`.)

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
