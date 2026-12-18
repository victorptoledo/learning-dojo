Add shuffles. Rows are now `(key, value)` pairs.

| Name | Does |
| --- | --- |
| `partition_for(key, partitions)` | `zlib.crc32(repr(key).encode()) % partitions`: the same key, the same partition, on every run |
| `ds.partition_by(partitions=None)` | moves every pair to `partition_for(key, n)` |
| `ds.reduce_by_key(f, partitions=None)` | one pair per key, its values combined with `f` |
| `ds.group_by_key(partitions=None)` | one `(key, [values])` per key, values in the order they arrive |
| `ctx.shuffle_records` | pairs written to the shuffle so far |

`partitions` defaults to the parent's count. Each shuffle adds `name(n)` to the plan
(`"reduce_by_key(3)"`).

**How a shuffle runs.** It stays lazy. The first time any of its partitions is needed, it reads
every parent partition (one task each), writes each pair to the bucket of its key (one
`shuffle_records` each) and keeps the buckets: later actions read them again without a new
shuffle, as Spark reuses shuffle files. `reduce_by_key` first combines the pairs of each parent
partition (the **map-side combine**), so it writes one pair per key per partition instead of
every pair, then combines again in each bucket. `group_by_key` cannot do that.
