# Range Shards

Practice for *Partition Rebalancer*. That kata moved partitions that never change. Here a **shard** has a range of keys, and it splits when it is full. This is how many databases grow from one server to a thousand. Write `RangeShards(int most)`.

At the start there is one shard, `1`, for all keys. Keys are compared as text.

| Method | What it does |
| --- | --- |
| `int put(String key, String value)` | stores it and returns the number of the shard that has it **after** the call. When a shard has more than `most` keys, it splits |
| `Optional<String> get(String key)` | the value |
| `Set<Integer> shardsFor(String from, String to)` | the shards that a query for `from <= key < to` must ask, in the order of their ranges. An empty range needs none |
| `List<Shard> shards()` | all shards in the order of their ranges, each with its number, its first possible key (`""` for the first one) and how many keys it has |

A **split**: a shard with `n` keys keeps the `n / 2` smallest ones. The others go to a new shard with the next free number, and its range starts at its smallest key. Putting a key that is already there changes only the value.

Then look at the trap of this design. Put the keys `2030-01-01`, `2030-01-02`, … one after the other: every write goes to the **last** shard, and the others are half empty and bored. `static double hottest(List<Integer> writes)` measures that: the part of the writes that went to the busiest shard (0 for an empty
list).

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
