# The Middle One

Practice for *Heap and Trees*. A sensor sends numbers all day, and a screen shows the **median**: the number in the middle when all of them are in order. Sorting again after every number is too slow. Write `RunningMedian` with
**two heaps**:

- `low` has the smaller half, and its biggest number is on top (a max-heap);
- `high` has the bigger half, and its smallest number is on top (a min-heap).

The middle is always at the top of one or both.

| Method | What it does | Cost |
| --- | --- | --- |
| `add(int value)` | adds a number | O(log n) |
| `double median()` | the middle number. With an even count, the mean of the two in the middle. Without numbers: `NoSuchElementException` | O(1) |
| `int size()` | how many numbers there are | O(1) |

Two rules must be true after every `add`: no number in `low` is bigger than a number in `high`, and `low` has as many numbers as `high` or one more. A short way to keep both: put the new number in `low`, move the top of `low`
to `high`, and if `high` has more numbers now, move its top back.

Use `java.util.PriorityQueue`: you wrote your own heap already. Be careful with the mean: the sum of two `int`s can be too big for an `int`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
