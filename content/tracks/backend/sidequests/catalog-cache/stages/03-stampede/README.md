**One load per key.** When several threads miss the same key at once, only the first calls the
store; the others wait for its answer and return it (each still counts as a miss). If that
load throws, every waiter gets the same exception and nothing is cached. A load that an
invalidation made stale (stage 2) is not joined by readers that arrive after the
invalidation: they start a new load.

**Stale while revalidate.** Add a constructor `CatalogCache(store, clock, capacity, refresher)`
with an `Executor` for background refreshes. With it, an expired entry **with a product** is
still served for 30 seconds after its expiry (`STALE_GRACE`):

| Case | `get` does |
|---|---|
| expired less than 30 seconds ago, no refresh of that key running | returns the old product (a hit) and hands one refresh to `refresher.execute` |
| expired less than 30 seconds ago, a refresh already running | returns the old product (a hit), schedules nothing |
| expired 30 seconds ago or more, or a negative entry | a plain miss, as before |

A refresh loads in the background and caches the answer under the stage 2 rule. When it fails,
the old product keeps being served until its grace ends, and the next request schedules a new
refresh. The three-argument constructor has no refresher and no grace.

> [!TIP]
> Keep the loads in flight in a map from key to `CompletableFuture`: whoever puts the future in
> the map loads, everyone else calls `join()`. An invalidation removes the key from that map
> too.
