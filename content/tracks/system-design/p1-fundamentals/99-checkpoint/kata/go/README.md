# Sharded Cache Client (Go)

You write the client of a key-value cache spread over several **shards** (servers). The pieces
of this phase are given, already working: `HashRing` (with `NodesFor`), `BloomFilter` and the
`Shard` interface with its errors (`shard.go`). You write `ShardedClient` in `client.go`.

```go
client, err := sharded.NewShardedClient(shards, 100, 2, 3) // 100 virtual nodes, 2 replicas, down after 3 failures
acks, err := client.Put("user:42", "Ada")                  // stored on 2 shards: acks is 2
value, found := client.Get("user:42")                      // "Ada", true
```

## `NewShardedClient(shards map[string]Shard, virtualNodes, replicas, failureThreshold int) (*ShardedClient, error)`

- Every shard name is added to a `HashRing` with `virtualNodes` points each. All shards start
  **healthy**.
- No shards, or `virtualNodes`, `replicas` or `failureThreshold` below 1, return an error.
- The **preference list** of a key is `ring.NodesFor(key, replicas)`. The ring never changes: a
  shard that is down keeps its place and simply gets skipped, so its keys come back with it.

## `Put(key, value)` → number of acknowledgements

- Writes to every **healthy** shard of the preference list, in order.
- A shard that returns `ErrShardUnavailable` counts a **failure**; after `failureThreshold`
  **consecutive** failures it is marked **down**. A success resets its count.
- After a successful write, the key is added to that shard's **Bloom filter** (one
  `ForCapacity(100_000, 0.01)` per shard).
- If no shard acknowledged, return 0 and an error that wraps `ErrUnavailable`.

## `Get(key)` → `(value string, found bool)`

- Asks the **healthy** shards of the preference list, in order, and returns the first value
  found.
- **Skip** (do not call) a shard whose Bloom filter says the key was never written there, and
  count it in `SkippedByFilter()`.
- A shard that returns an error counts a failure (as in `Put`) and the next one is tried. If no
  shard has the value, return `"", false`: a read never fails.

## Health

- `Healthy()`: the names of the healthy shards, sorted.
- `Probe()`: calls `Ping()` on every shard that is **down**; one that answers `true` is healthy
  again with its failure count reset. Healthy shards are not pinged.

The shards start empty and only this client writes to them, so the filters know every key a
shard can hold.

> Tip: keep a small mutable record per shard: its `Shard`, its filter, its consecutive failures
> and whether it is down. A `map[string]*shardState` is enough: the pointer lets you change a
> state in place.
