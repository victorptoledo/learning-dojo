Write `Deprecations`: retire an operation in the open.

| Method | Does |
| --- | --- |
| `deprecate(operation, deprecatedAt, sunset, link)` | announces it; a sunset not after the deprecation is an `IllegalArgumentException` |
| `headers(operation)` | none for an operation not deprecated; otherwise, in this order, `Deprecation: @<epoch seconds of deprecatedAt>` (RFC 9745), `Sunset: <RFC 1123 date in GMT>` (RFC 8594) and `Link: <link>; rel="deprecation"` |
| `brownout(operation, start, length)` | schedules a window in which the operation already fails; only for a deprecated operation (else `IllegalStateException`) |
| `respond(client, operation, now)` | records the call and returns its status: `410` from the sunset on and during a brownout (start included, end excluded), `200` otherwise |
| `stillUsing(operation, since)` | the sorted distinct clients that called it at or after `since` |
| `readyToRemove(operation, now, quiet)` | deprecated, and nobody called it during the `quiet` period before `now` |

> [!TIP]
> Headers reach the code, not the people. Brownouts (short, announced outages of the old
> operation) are what make the last clients notice before the real sunset does.
