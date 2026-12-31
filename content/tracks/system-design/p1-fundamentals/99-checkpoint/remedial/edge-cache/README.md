# The Edge Cache

Practice for *Checkpoint 1*. A CDN has small servers near the visitors. Each one keeps copies of what the **origin** said. Write one of them, `Edge(Origin origin, Clock clock)`. The origin returns an `Answer(body, maxAge, tags)`: `maxAge` says how many seconds a copy is good, and `0` means "do not keep this".

`Edge.Reply get(String path)` returns the body and where it came from:

| `source` | When |
| --- | --- |
| `HIT` | there is a copy, and it is younger than its `maxAge` |
| `MISS` | there is no good copy: ask the origin, and keep the answer when `maxAge` is above 0 |
| `STALE` | there is an old copy, and the origin **throws**: better an old page than an error. A copy can be used like this until it is `maxAge` + 1 hour old |

- When the origin throws and there is no such copy, the exception goes to the visitor. Errors are never kept.
- A new answer replaces the old copy. When the new answer has `maxAge` 0, the old copy is thrown away.
- `int purge(String tag)` throws away all copies that have this tag, so that a new price is visible at once. It returns how many. A purged copy cannot come back as `STALE`: somebody had a reason to purge it.
- `double hitRatio()` is the part of the replies that did not ask the origin with success: `(HIT + STALE) / all replies`. Without replies it is 0. A `get` that throws is no reply.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
