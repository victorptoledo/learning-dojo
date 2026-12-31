# Sharded Cache Client (TypeScript)

You write the client of a key-value cache spread over several **shards** (servers). The pieces
of this phase are given, already working: `HashRing` (`hashRing.ts`, with `nodesFor`),
`BloomFilter` (`bloomFilter.ts`) and the `Shard` interface with its errors (`shard.ts`). You
write `ShardedClient` in `shardedClient.ts`. A shard is across the network, so every call to it
returns a **promise**.

```ts
const client = new ShardedClient(shards, 100, 2, 3); // 100 virtual nodes, 2 replicas, down after 3 failures
await client.put("user:42", "Ada"); // stored on 2 shards, so it resolves to 2
await client.get("user:42"); // "Ada"
```

## `new ShardedClient(shards, virtualNodes, replicas, failureThreshold)`

- `shards` is a `ReadonlyMap<string, Shard>`; every name is added to a
  `HashRing(virtualNodes)`. All shards start **healthy**.
- No shards, or `virtualNodes`, `replicas` or `failureThreshold` below 1, throw `RangeError`.
- The **preference list** of a key is `ring.nodesFor(key, replicas)`. The ring never changes: a
  shard that is down keeps its place and simply gets skipped, so its keys come back with it.

## `put(key, value)` → number of acknowledgements

- Writes to every **healthy** shard of the preference list, in order.
- A shard that rejects with `ShardUnavailableError` counts a **failure**; after
  `failureThreshold` **consecutive** failures it is marked **down**. A success resets its
  count.
- After a successful write, the key is added to that shard's **Bloom filter** (one
  `BloomFilter.forCapacity(100_000, 0.01)` per shard).
- If no shard acknowledged, reject with `UnavailableError`.

## `get(key)` → the value, or `undefined`

- Asks the **healthy** shards of the preference list, in order, and returns the first value
  found.
- **Skip** (do not call) a shard whose Bloom filter says the key was never written there, and
  count it in `skippedByFilter()`.
- A shard that rejects counts a failure (as in `put`) and the next one is tried. If no shard
  has the value, resolve to `undefined`: a read never rejects.

## Health

- `healthy()`: the names of the healthy shards, sorted, as an array.
- `probe()`: calls `ping()` on every shard that is **down**; one that answers `true` is healthy
  again with its failure count reset. Healthy shards are not pinged.

The shards start empty and only this client writes to them, so the filters know every key a
shard can hold.

> Tip: keep a small mutable record per shard: its `Shard`, its filter, its consecutive failures
> and whether it is down. A `Map<string, ShardState>` by name is enough. Ask the shards of a
> write one after the other with `await`, in the order of the list.
