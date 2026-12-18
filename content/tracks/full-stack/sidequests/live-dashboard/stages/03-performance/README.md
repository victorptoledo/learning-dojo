Add the tools that keep the dashboard fast.

**`checkBudget(resources, budget)`**: sum bytes per type and in all (`total`); return a
`{ type, used, budget, over }` for each budget exceeded, the largest overage first (ties by
type).

**Server-Timing**: `formatServerTiming(entries)` writes `name;dur=12.3;desc="text"` entries
joined by `, ` (duration rounded to 0.1, quotes and backslashes in the description escaped; a
name that is not letters, digits, `_` or `-` is an `Error`). `parseServerTiming(header)` reads
them back, spaces around `;` and `,` allowed, and `slowest(header)` returns the entry with the
largest duration, or `null` if none has one. The browser shows this header in its network
panel: it is the cheapest way to see where a request spent its time.

**`cached(load, ttlMs, now)`** returns a function of a key that:

- answers from the cache while the value is younger than `ttlMs` (`now() - loadedAt < ttlMs`);
- otherwise starts **one** load per key: callers that arrive while it runs get the same promise
  (request coalescing, so a cold cache does not stampede the database);
- does not cache failures: everyone waiting gets the error, and the next call tries again.
