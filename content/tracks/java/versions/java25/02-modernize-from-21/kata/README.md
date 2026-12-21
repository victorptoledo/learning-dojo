# Modernize Java 21 Code

A sensor service was written for Java 21 and now runs on Java 25. Its code in `Readings.java`
and `HitCounter.java` is **correct**: the behaviour tests pass already. Your job is to replace
three Java 21 workarounds with the Java 25 way, **without changing what the code does**:

1. `Readings.movingAverage(values, size)` builds sliding windows by hand. Use
   `Gatherers.windowSliding` (final in Java 24). Keep the rules: only full windows count, an
   empty or short list gives an empty result, and a `size` below 1 throws
   `IllegalArgumentException`.
2. `Readings.parseAll(texts)` skips texts that are not numbers. Its `catch` names an exception
   it never uses: make it an unnamed variable, `_` (final in Java 22).
3. `HitCounter` guards its map with a `ReentrantLock`, only because on Java 21 a virtual thread
   that blocks inside `synchronized` stays pinned to its carrier. Java 24 removed that limit:
   use `synchronized` methods (or a concurrent map) and remove the lock.

The grading tests check the behaviour and, in tests whose names contain `structure`, the source
of the two files.

> Tip: `Gatherers.windowSliding(3)` turns a short list into **one** short window, which the old
> code skipped; filter windows by their size.
