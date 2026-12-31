# The Next Free Place

Practice for *Hash Map*. That map kept a list in every bucket. Many real tables use **open addressing** instead: one array, and when the place of a value is taken, it goes to the next free one. Write `IntSet`, a set
of `int` values with **linear probing**.

- The table starts with **8** places, and the length is always a power of two.
- A value starts looking at `home(value) = (value * 0x9E3779B9) >>> (32 - log2(length))`. It is done in the starter.
- **`contains(value)`** goes from the home place to the right, and from the last place back to the first. It stops at the value (`true`) or at an empty place (`false`).
- **`add(value)`** does the same walk and puts the value in the empty place. It returns `false` when the value was there already.
- After an add, when **more than half** of the places are used, make a table twice as long and add every value again. Its home is different in the new table.
- `size()` and `places()` (the length of the table).

`0` is a value like any other, so a `0` in an `int[]` cannot mean "empty". Use a second array `boolean[] used`.

There is no `remove`, and that is not an accident: an emptied place would cut the walk to the values behind it.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
