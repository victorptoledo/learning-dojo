# Sharded Cache Client (Python)

You write the client of a key-value cache spread over several **shards** (servers). The pieces
of this phase are given, already working: `HashRing` (`hash_ring.py`, with `nodes_for`),
`BloomFilter` (`bloom_filter.py`) and the `Shard` protocol with its errors (`shard.py`). You
write `ShardedClient` in `sharded_client.py`.

```python
client = ShardedClient(shards, 100, 2, 3)  # 100 virtual nodes, 2 replicas, down after 3 failures
client.put("user:42", "Ada")  # stored on 2 shards, so it returns 2
client.get("user:42")  # "Ada"
```

## `ShardedClient(shards, virtual_nodes, replicas, failure_threshold)`

- `shards` is a mapping from name to `Shard`; every name is added to a
  `HashRing(virtual_nodes)`. All shards start **healthy**.
- No shards, or `virtual_nodes`, `replicas` or `failure_threshold` below 1, raise `ValueError`.
- The **preference list** of a key is `ring.nodes_for(key, replicas)`. The ring never changes:
  a shard that is down keeps its place and simply gets skipped, so its keys come back with it.

## `put(key, value)` → number of acknowledgements

- Writes to every **healthy** shard of the preference list, in order.
- A shard that raises `ShardUnavailableError` counts a **failure**; after `failure_threshold`
  **consecutive** failures it is marked **down**. A success resets its count.
- After a successful write, the key is added to that shard's **Bloom filter** (one
  `BloomFilter.for_capacity(100_000, 0.01)` per shard).
- If no shard acknowledged, raise `UnavailableError`.

## `get(key)` → the value, or `None`

- Asks the **healthy** shards of the preference list, in order, and returns the first value
  found.
- **Skip** (do not call) a shard whose Bloom filter says the key was never written there, and
  count it in `skipped_by_filter()`.
- A shard that raises counts a failure (as in `put`) and the next one is tried. If no shard has
  the value, return `None`: a read never raises.

## Health

- `healthy()`: the names of the healthy shards, sorted, as a list.
- `probe()`: calls `ping()` on every shard that is **down**; one that answers `True` is healthy
  again with its failure count reset. Healthy shards are not pinged.

The shards start empty and only this client writes to them, so the filters know every key a
shard can hold.

> Tip: keep a small mutable record per shard: its `Shard`, its filter, its consecutive failures
> and whether it is down. A small `@dataclass(slots=True)` in a dict by name is enough.
