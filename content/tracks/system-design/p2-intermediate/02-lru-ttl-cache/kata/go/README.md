# LRU + TTL Cache (Go)

`Cache[K, V]` (package `lru`) holds at most `capacity` entries. Each entry expires `ttl` after
it was written; the least recently **used** entry (read or written) is evicted when room is
needed. "Now" always comes from the `now` function, never from `time.Now()`.

## `New[K, V](capacity int, defaultTTL time.Duration, now func() time.Time) (*Cache[K, V], error)`

- A capacity below 1, or a TTL that is zero or negative, returns an error.

| Method | Behaviour |
| --- | --- |
| `Put(key, value)` | stores with the default TTL |
| `PutTTL(key, value, ttl) error` | stores with its own TTL; overwriting a key replaces value and expiry and makes it the most recent |
| `Get(key)` | `(value, true)`, or the zero value and `false`; a hit makes the entry the most recent |
| `GetOrLoad(key, loader)` | the cached value, or calls `loader func(K) (V, error)` **once**, stores the result and returns it. A loader that fails stores nothing and its error is returned |
| `Invalidate(key)` | removes the key; `true` if it was there and not expired |
| `Len()` | live entries only (expired ones are removed first) |
| `Stats()` | `Stats{Hits, Misses, Evictions, Expirations}` |

## The rules

- An entry written at `t` with TTL `d` is **expired from `t + d` on** (at exactly `t + d` it is
  gone).
- `Get` of an expired entry removes it: one **expiration** and one **miss**.
- `Get` and `GetOrLoad` count a **hit** or a **miss**. `Put` counts neither.
- Inserting a **new** key into a full cache first removes every expired entry (each counts as
  an **expiration**). Only if it is still full is the least recently used entry removed: one
  **eviction**.
- The cache is **safe for concurrent use**, and `GetOrLoad` never runs the loader twice for the
  same missing key at the same time: 16 goroutines asking for one cold key cause one load.

> Tip: a `container/list` in **access order** plus a map from key to `*list.Element` gives you
> O(1) for everything: `MoveToBack` on every use, and `Front` is the least recently used. One
> `sync.Mutex` is enough here, and holding it while loading is what makes `GetOrLoad` load once
> (a production cache would lock per key). A Go mutex is not reentrant, so exported methods
> should call unexported ones that expect the lock.
