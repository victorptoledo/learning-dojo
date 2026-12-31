# A Set in One Number

Practice for *Greedy and Bits Toolkit*. A set of small numbers (from `0` to `63`) fits in one `long`: the bit number `i` says if `i` is in the set. Compilers, chess programs and Java's `EnumSet` work like this. Write the record `SmallSet(long bits)`.

| Method | What it does |
| --- | --- |
| `with(i)`, `without(i)` | a new set with or without the number |
| `contains(i)` | is it in the set? |
| `size()` | how many numbers there are |
| `union(other)`, `intersection(other)`, `minus(other)` | new sets |
| `isSubsetOf(other)` | is every number of this set in the other one? |
| `toList()` | the numbers in order. Visit only the bits that are set: `Long.numberOfTrailingZeros(bits)` finds the lowest one, `bits & (bits - 1)` removes it |
| `subsets()` | all subsets as a list, from the set itself down to the empty one, with **falling** `bits` |

- A number outside `0 … 63` throws `IllegalArgumentException`. Java does not complain by itself: `1L << 64` is the same as `1L << 0`.
- Write `1L << i`. With `1 << i` the shift is made in an `int`, and the numbers from 32 on go wrong.
- For `subsets`: start with `sub = bits`, and go on with `sub = (sub - 1) & bits` until you had `0`. This jumps from one subset to the next smaller one and never leaves the set.

Except in `toList` and `subsets`, no loop is needed.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
