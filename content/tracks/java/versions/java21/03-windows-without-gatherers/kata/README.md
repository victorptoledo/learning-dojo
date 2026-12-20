# Windows Without Gatherers

A dashboard shows readings in groups: pages of fixed size, and a moving average over the
last few readings. On Java 24 and later, `Gatherers.windowFixed(n)` and
`Gatherers.windowSliding(n)` do the grouping. This project is on **Java 21**: the kata's
`pom.xml` sets `maven.compiler.release` to 21, and the dojo compiles it with
`--release 21`, so `Stream.gather` and `Gatherers` do not exist here.

Implement `Windows`, with the results that the Java 24 gatherers would give:

1. `fixed(items, size)`: consecutive windows of `size` items. The last window may be
   shorter. `fixed([1, 2, 3, 4, 5], 2)` is `[[1, 2], [3, 4], [5]]`.
2. `sliding(items, size)`: every run of `size` consecutive items, each window one step
   after the previous. `sliding([1, 2, 3, 4, 5], 3)` is `[[1, 2, 3], [2, 3, 4], [3, 4, 5]]`.
   When the list is **shorter** than `size`, there is **one** window with all the items:
   `sliding([1, 2], 3)` is `[[1, 2]]`.
3. `movingAverage(values, size)`: the average of each **full** sliding window, as a
   `double`. `movingAverage([2, 4, 6, 8], 2)` is `[3.0, 5.0, 7.0]`. A list shorter than
   `size` has no full window, so the answer is empty.

For all three:

- An empty list gives an empty list.
- A `size` below 1 throws `IllegalArgumentException`.
- The returned lists, and the windows in them, are **unmodifiable** and do not change when
  the caller later changes the list it passed in.

> Tip: `items.subList(from, to)` is a view; `List.copyOf(...)` turns it into an
> unmodifiable copy.
