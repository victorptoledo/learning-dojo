# LRU + TTL Cache (Python)

`LruTtlCache[K, V]` holds at most `capacity` entries. Each entry expires `ttl` after it was
written; the least recently **used** entry (read or written) is evicted when room is needed.
"Now" always comes from the `now` function, never from the system clock.

## `LruTtlCache(capacity: int, default_ttl: timedelta, now: Callable[[], datetime])`

- A capacity below 1, or a TTL that is zero or negative, raises `ValueError`.

| Method | Behaviour |
| --- | --- |
| `put(key, value)` | stores with the default TTL |
| `put(key, value, ttl)` | stores with its own TTL; overwriting a key replaces value and expiry and makes it the most recent |
| `get(key)` | the value, or `None`; a hit makes the entry the most recent |
| `get_or_load(key, loader)` | the cached value, or calls `loader(key)` **once**, stores the result and returns it |
| `invalidate(key)` | removes the key; `True` if it was there and not expired |
| `size()` | live entries only (expired ones are removed first) |
| `stats()` | `CacheStats(hits, misses, evictions, expirations)` |

## The rules

- An entry written at `t` with TTL `d` is **expired from `t + d` on** (at exactly `t + d` it is
  gone).
- `get` of an expired entry removes it: one **expiration** and one **miss**.
- `get` and `get_or_load` count a **hit** or a **miss**. `put` counts neither.
- Inserting a **new** key into a full cache first removes every expired entry (each counts as
  an **expiration**). Only if it is still full is the least recently used entry removed: one
  **eviction**.
- The cache is **thread-safe**, and `get_or_load` never runs the loader twice for the same
  missing key at the same time: 16 threads asking for one cold key cause one load.

> Tip: an `OrderedDict` with `move_to_end(key)` on every use keeps entries in **access order**,
> so its first key is the least recently used. Store a pair of value and expiry. One
> `threading.RLock` is enough here, and holding it while loading is what makes `get_or_load`
> load once (a production cache would lock per key).
