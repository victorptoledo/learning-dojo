# The First Bad Build

Practice for *Search Toolkit*. The builds of a program were good for a long time, then one broke it, and every build after it is bad too: `good, good, good, bad, bad`. A test of one build takes an hour. Write one search
in `FirstTrue` and use it three times.

**`long firstTrue(long low, long high, LongPredicate test)`**: `test` is `false` for the first numbers and `true` for all numbers after some point. Returns the first number in `low … high - 1` with `true`, or `high` when
there is none.

- Never test a number twice, and never test `high`.
- Look at the middle: `true` means that the answer is there or before it, `false` means that it is after it. Stop when nothing is left between them.
- `low + high` can be bigger than a `long` can hold. `low + (high - low) / 2` cannot.

**`long squareRoot(long n)`**: the biggest `r` with `r * r <= n`, for `n` from `0` to `Long.MAX_VALUE`. Without `Math.sqrt`. Because `r * r` can be too big for a `long`, compare `r > n / r`.

**`int count(int[] sorted, int value)`**: how often the value is in the sorted array. Search for the first position with a number `>= value` and the first one with a number `> value`. Do not count one by one: all of the array can be the same number.

Both must call `firstTrue`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
