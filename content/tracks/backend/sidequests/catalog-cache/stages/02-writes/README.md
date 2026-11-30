Add the writes, and make the whole cache safe to call from many threads at once.

| Method | Does |
|---|---|
| `update(product)` | `store.save(product)`, **then** drops that product's entry (the next `get` loads the new one) |
| `invalidate(id)` | drops one entry, for changes made by another service; an id that is not cached is fine |
| `invalidateAll()` | drops every entry |

The race to close: a reader misses, loads the **old** price, and while it is on its way back
an update saves the new price and drops the entry. If the reader now caches what it loaded,
the old price stays for 60 seconds. So a load that started before an invalidation of its key
(or an `invalidateAll`) returns its answer to its caller but does **not** cache it.

Two more rules:

- Never call the store while holding a lock: a slow load must not block hits on other keys.
- The counters must stay exact under concurrent calls.

> [!TIP]
> Give each key a version that every invalidation increments, plus one counter for
> `invalidateAll`. Note them before the load; after it, cache only if they have not moved.
