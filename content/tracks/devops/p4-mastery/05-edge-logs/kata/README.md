# Edge Logs

A reverse proxy in front of your services writes one access line per request. Before those
lines are useful in Loki, Elasticsearch or any log store, a shipper (Fluent Bit, Vector,
Logstash) **parses** them into fields, fixes the client address, **redacts** secrets and
ships JSON. You write that step and a small report on top of it, with bash and `jq`.

## The log format

The proxy is configured with this format (one line, shown wrapped):

```text
$remote_addr - $remote_user [$time_local] "$request" $status $body_bytes_sent "$http_referer"
"$http_user_agent" rt=$request_time urt=$upstream_response_time cache=$upstream_cache_status
upstream=$upstream_addr xff="$http_x_forwarded_for"
```

`access.log` has three examples. `-` means "no value".

## 1. `parse.sh [FILE]` (stdin without a file)

One compact JSON object per valid line, keys in exactly this order:

| Key | Value |
| --- | --- |
| `time` | ISO 8601 with the original offset: `18/Dec/2026:10:00:01 -0300` → `2026-12-18T10:00:01-03:00` |
| `client` | see below |
| `method`, `path` | from the request line; `path` stops before `?` |
| `query` | the text after `?`, redacted; `null` without `?` |
| `status`, `bytes` | numbers; `bytes` `-` is `0` |
| `ua` | the user agent |
| `duration_ms`, `upstream_ms` | `rt` and `urt` in milliseconds, rounded; `upstream_ms` is `null` for `-` (a cache hit never reached a backend) |
| `cache`, `upstream` | the value, or `null` for `-` |

**Client address.** `TRUSTED_PROXIES` holds the addresses of your own proxies, separated by
spaces. If `remote_addr` is not one of them, it is the client and `X-Forwarded-For` is ignored
(anyone can send that header). Otherwise, walk the list `X-Forwarded-For` entries followed by
`remote_addr` from the **right**, and the first address that is not a trusted proxy is the client;
if all are trusted, the leftmost one is.

**Redaction.** In the query, the value of any parameter named `token`, `password`, `secret` or
`api_key` (in any letter case) becomes `REDACTED`, keeping the name as written:
`Token=abc` → `Token=REDACTED`. Other parameters stay as they are.

**Malformed lines** (not in the format, or a date that cannot be read) are skipped. If any were,
print `parse: skipped N malformed lines` on stderr. The exit code is 0.

## 2. `report.sh [FILE]` (stdin without a file)

Reads the JSON lines and prints:

```text
requests 6
cache_hit_rate 50%
upstream a:80 requests 3 errors 2 p95_ms 890
upstream b:80 requests 1 errors 0 p95_ms 8
slowest GET /b 900ms
```

- `cache_hit_rate`: `HIT` lines among the lines whose `cache` is not `null`, as a rounded
  percentage; `n/a` when none has a cache status.
- One `upstream` line per upstream (lines with `upstream` `null` are left out), sorted by name:
  its requests, its responses with status 500 or more, and the **p95** of its `upstream_ms` by
  nearest rank (the value at position ⌈0.95 × n⌉ of the sorted values; `n/a` if none).
- `slowest`: the request with the largest `duration_ms`, the first one on a tie; no line for
  empty input.

There are 2 tests in `tests/visible.bats` and 11 hidden ones; ShellCheck checks both scripts.
