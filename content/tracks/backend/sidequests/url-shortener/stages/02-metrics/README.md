Before it runs anywhere, the service must say how it is doing. Add `GET /metrics` in the
Prometheus text format (`Content-Type: text/plain; version=0.0.4`), with these three
metrics, each after its `# TYPE` line:

```text
# TYPE shortener_links gauge
shortener_links 2
# TYPE shortener_redirects_total counter
shortener_redirects_total 5
# TYPE shortener_requests_total counter
shortener_requests_total{status="201"} 2
shortener_requests_total{status="301"} 5
shortener_requests_total{status="404"} 1
```

| Metric | Meaning |
|---|---|
| `shortener_links` | how many links the service knows, **including the ones loaded from the file** |
| `shortener_redirects_total` | redirects served since the service was opened |
| `shortener_requests_total{status="..."}` | requests answered since it was opened, by status code, one line per code seen (sorted by code); `/metrics` itself is not counted |

The counters start at zero on each `Open`; the gauge does not, because it counts what is in
the file. Requests arrive at the same time: the tests check the totals after concurrent
redirects, under the race detector.

> [!TIP]
> Wrap the handler: a small `http.ResponseWriter` that remembers the code passed to
> `WriteHeader` (and `200` when nobody calls it) tells you the status of every answer.
