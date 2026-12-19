Write `Store`: series by name, used by many threads at once. A stub shows its methods.

- `append(name, time, value)` creates the series on its first point. A point whose time is
  not after the series' last one is **rejected**: `append` returns `false` and `rejected()`
  counts it (many writers race, so a late point is normal, not an error).
- Names are 1 to 200 of `a-z 0-9 _ .`; any other name, or `null`, throws
  `IllegalArgumentException`.
- `names()` sorted; `size(name)`, `range(...)` and `downsample(...)` as in `Series`, with an
  unknown series empty (its arguments are still checked); `bytesUsed()` of the whole store.

The tests run hundreds of virtual threads that append and read at the same time. Two threads
must never touch one series at once, but threads on different series must not wait for each
other: one lock per series (a `ReentrantReadWriteLock` lets readers share it), a
`ConcurrentHashMap` with `computeIfAbsent` to create each series once, and a `LongAdder` for
the counter. Check the order and append under the same lock, or two threads can both pass the
check.
