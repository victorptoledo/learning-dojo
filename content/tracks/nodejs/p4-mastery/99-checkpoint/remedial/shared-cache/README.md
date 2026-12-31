# Ask Once

Practice for *Checkpoint 4*. The heart of the gateway, alone. A page asks for the exchange rate a hundred times a second, and
the bank answers in half a second. Write `createCache(load, { ttlMs, maxEntries, now })` in `cache.ts`. `load(key)` returns a
promise; the cache has one method, `get(key)`:

| Rule |
| --- |
| a value is used again until `ttlMs` milliseconds have passed since it **arrived**; at exactly `ttlMs` it is too old |
| while `load(key)` is running, everybody who asks for the same key waits for the same call |
| different keys do not wait for each other |
| a failed call is not kept: everyone who waited gets the error, and the next `get` calls `load` again |
| there are never more than `maxEntries` stored values. When a new one does not fit, the one that **arrived** first goes |

`now` returns the time in milliseconds and is `Date.now` by default. The tests pass their own clock.

A `Map` remembers the order in which keys were added, so `map.keys().next().value` is the oldest one. Setting a key that is
already there keeps its old place: delete it first.

Why share calls? Without it, a value that expires under load sends a hundred requests to the slow bank at once. It is called
a cache stampede.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
