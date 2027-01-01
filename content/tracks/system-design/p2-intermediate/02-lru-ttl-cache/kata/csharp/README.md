# LRU + TTL Cache (C#)

`LruTtlCache<TKey, TValue>` holds at most `capacity` entries. Each entry expires `ttl` after it
was written; the least recently **used** entry (read or written) is evicted when room is
needed. "Now" always comes from the `TimeProvider` (`GetUtcNow()`).

## `LruTtlCache<TKey, TValue>(int capacity, TimeSpan defaultTtl, TimeProvider clock)`

- A capacity below 1, or a TTL that is zero or negative, throws `ArgumentException` (or a
  subclass, such as `ArgumentOutOfRangeException`).

| Method | Behaviour |
| --- | --- |
| `Put(key, value)` | stores with the default TTL |
| `Put(key, value, ttl)` | stores with its own TTL; overwriting a key replaces value and expiry and makes it the most recent |
| `TryGet(key, out value)` | `true` and the value, or `false`; a hit makes the entry the most recent |
| `GetOrLoad(key, loader)` | the cached value, or calls the `Func<TKey, TValue>` **once**, stores the result and returns it |
| `Invalidate(key)` | removes the key; `true` if it was there and not expired |
| `Count` | live entries only (expired ones are removed first) |
| `Stats` | `CacheStats(Hits, Misses, Evictions, Expirations)` |

## The rules

- An entry written at `t` with TTL `d` is **expired from `t + d` on** (at exactly `t + d` it is
  gone).
- `TryGet` of an expired entry removes it: one **expiration** and one **miss**.
- `TryGet` and `GetOrLoad` count a **hit** or a **miss**. `Put` counts neither.
- Inserting a **new** key into a full cache first removes every expired entry (each counts as
  an **expiration**). Only if it is still full is the least recently used entry removed: one
  **eviction**.
- The cache is **thread-safe**, and `GetOrLoad` never runs the loader twice for the same
  missing key at the same time: 16 threads asking for one cold key cause one load.

> Tip: a `LinkedList` of entries in **access order** plus a `Dictionary` from key to its
> `LinkedListNode` gives you O(1) for everything: move a node to the end on every use, and the
> first node is the least recently used. One `Lock` is enough here, and holding it while
> loading is what makes `GetOrLoad` load once (a production cache would lock per key).
