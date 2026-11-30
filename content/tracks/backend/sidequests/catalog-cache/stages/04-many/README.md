A category page shows 40 products. Forty `get` calls on a cold cache are forty queries: the N+1
problem, moved into the cache. Add `getMany(ids) -> Map<String, Optional<Product>>`.
`BulkProductStore.java` is added for you: a store that loads many ids in one round trip.

| Rule | Detail |
|---|---|
| the answer | one entry per distinct id, in the order the ids first appear, the value as `get` would return it |
| hits | answered from the cache, as in `get` (each distinct id counts once in `Stats`) |
| misses | when the store is a `BulkProductStore`, **one** `loadAll` call with every missing id in page order; otherwise one `load` per missing id |
| caching | what was loaded is cached like a `get` would: 60 seconds for a product, 10 for an id `loadAll` left out, the LRU limit, and not when an invalidation came in while loading (stage 2) |
| failure | an exception from the store reaches the caller and nothing is cached |
| no misses | the store is not called at all |

`getMany` does not need to join the loads in flight of stage 3, nor serve stale entries: an
expired entry is a miss.

> [!TIP]
> Note the stamps of the missing ids under the lock, load outside it, then cache under the lock
> with the same `keep` method `get` uses.
