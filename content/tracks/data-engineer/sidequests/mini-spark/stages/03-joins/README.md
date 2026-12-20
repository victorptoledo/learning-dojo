Join pair datasets.

| Name | Does |
| --- | --- |
| `ds.join(other, how="inner", broadcast_threshold=10)` | `(key, (left value, right value))` for every matching pair; with `how="left"`, a left pair with no match gives `(key, (value, None))`; another `how` is a `ValueError` |
| `ds.partition_sizes()` | the number of rows in each partition (an action) |
| `ds.salted_join(other, salts)` | the same rows as an inner shuffle join, with each key spread over `salts` partitions; fewer than 1 salt is a `ValueError` |
| `ctx.last_join` | `"broadcast"` or `"shuffle"`: what the last `join` chose |

**Choosing.** `join` counts `other` (an action). With at most `broadcast_threshold` rows it is
**broadcast**: collected into a dict of key → values and probed by every partition of `ds`, with
no shuffle; the result keeps `ds`'s partitions and the plan ends with `broadcast_join(how)`.
Otherwise both sides are partitioned by key into `max` of their partition counts and partition
`i` of one is joined with partition `i` of the other; the plan ends with `shuffle_join(how)`.

**Salting.** When one key holds most rows, one partition does most of the work. Give each left
row the key `(key, i % salts)` (`i` its position in its partition), give the right side one copy
of each row per salt, `(key, s)`, force a shuffle join, then put the plain key back.
