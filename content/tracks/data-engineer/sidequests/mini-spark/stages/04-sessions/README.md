Turn a click stream into sessions. Events are `{"user", "ts", "page"}` (`ts` in seconds).

| Name | Does |
| --- | --- |
| `ds.map_partitions(f)` | `f` gets an iterator over a whole partition and returns rows (narrow, plan `map_partitions`) |
| `ds.repartition_and_sort(key, sort_key, partitions=None)` | one shuffle by `key(row)`; each partition then holds whole keys, sorted by `sort_key` (plan `repartition_and_sort(n)`) |
| `sessionize(events, gap=1800, partitions=None)` | a dataset of sessions |
| `session_metrics(sessions)` | `{"sessions", "users", "bounce_rate", "avg_duration"}` for a list of sessions |

**Sessions.** Sort each user's events by `(user, ts, page)` with `repartition_and_sort`, then walk
each partition once with `map_partitions`: a user's next event belongs to the current session
when it comes at most `gap` seconds after that session's last event; otherwise it starts a new
one. A session is `{"user", "session": "<user>#<n>" (n from 1 per user), "start", "end",
"events", "landing" (first page), "exit" (last page), "duration" (end − start)}`.

**Metrics:** `bounce_rate` is the share of sessions with one event (2 decimals), `avg_duration`
the mean duration (1 decimal); all zero for no sessions.

> [!NOTE]
> This is the **secondary sort** pattern: the shuffle brings a key's rows together, the sort
> orders them, and the per-partition pass never holds more than one session in memory.
