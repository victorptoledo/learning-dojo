# LRU + TTL Cache (TypeScript)

`LruTtlCache<K, V>` holds at most `capacity` entries. Each entry expires `ttl` after it was
written; the least recently **used** entry (read or written) is evicted when room is needed.
"Now" always comes from the `now` function, never from `Date.now()`.

## `new LruTtlCache<K, V>(capacity, defaultTtlMs, now: () => number)`

- A capacity below 1, or a TTL that is zero or negative, throws `RangeError`. Every time is a
  number of milliseconds.

| Method | Behaviour |
| --- | --- |
| `put(key, value)` | stores with the default TTL |
| `put(key, value, ttlMs)` | stores with its own TTL; overwriting a key replaces value and expiry and makes it the most recent |
| `get(key)` | the value, or `undefined`; a hit makes the entry the most recent |
| `getOrLoad(key, loader)` | a promise of the cached value; on a miss it calls the async `loader(key)` **once**, stores the result and resolves to it. A loader that rejects stores nothing |
| `invalidate(key)` | removes the key; `true` if it was there and not expired |
| `size()` | live entries only (expired ones are removed first) |
| `stats()` | `{ hits, misses, evictions, expirations }` |

## The rules

- An entry written at `t` with TTL `d` is **expired from `t + d` on** (at exactly `t + d` it is
  gone).
- `get` of an expired entry removes it: one **expiration** and one **miss**.
- `get` and `getOrLoad` count a **hit** or a **miss**. `put` counts neither.
- Inserting a **new** key into a full cache first removes every expired entry (each counts as
  an **expiration**). Only if it is still full is the least recently used entry removed: one
  **eviction**.
- `getOrLoad` never runs the loader twice for the same missing key at the same time: 16 callers
  asking for one cold key before it arrives cause one load and share its promise. The first
  counts a miss, the other 15 count a hit.

> Tip: a `Map` remembers insertion order: delete a key and set it again on every use, and the
> first key of the map is always the least recently used. Store the value with its expiry. A
> second `Map` from key to the promise of the load in progress is what makes `getOrLoad` load
> once.
