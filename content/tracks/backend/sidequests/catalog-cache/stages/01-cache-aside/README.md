Write `get(id) -> Optional<Product>` and `stats() -> Stats`.

| Case | `get` does |
|---|---|
| a cached entry whose expiry is after now | returns it without calling the store: a **hit** |
| no entry, or an expired one | calls `store.load(id)`, caches the answer and returns it: a **miss** |

| Answer of the store | Cached for |
|---|---|
| a product | 60 seconds (`TTL`) from the load |
| empty (no such product) | 10 seconds (`NEGATIVE_TTL`): a burst of requests for a deleted product must not all reach the database |
| an exception | nothing is cached; the exception reaches the caller |

The cache holds at most `capacity` entries, negative ones included. When a new entry would go
past it, the **least recently used** entry goes (a hit counts as a use). A capacity below 1 is
an `IllegalArgumentException`.

`stats()` is `Stats(hits, misses, size)`: the hits and misses so far and the entries held now.

> [!TIP]
> `new LinkedHashMap<>(16, 0.75f, true)` keeps its keys in access order, least recently used
> first.
