# In the Same Array

Practice for *Sequence Toolkit*. Write the three methods of `InPlace`. All of them change the array they get, walk through it once and make **no other array**.

| Method | What it does |
| --- | --- |
| `int unique(int[] sorted)` | moves every different value to the front, in order, and returns how many there are. What comes after them does not matter |
| `void zerosLast(int[] values)` | moves all zeros to the end. The other values keep their order |
| `void mergeInto(int[] a, int count, int[] b)` | `a` has `count` sorted values and then free places, exactly one for each value of `b`. Merges the sorted `b` into `a` |

```text
unique([1, 1, 2, 5, 5, 5])            → 3, the array starts with 1, 2, 5
zerosLast([0, 3, 0, 1, 2])            → [3, 1, 2, 0, 0]
mergeInto([2, 5, 9, _, _], 3, [1, 6]) → [1, 2, 5, 6, 9]
```

In the first two, one index reads and another one writes, and the writer is never ahead of the reader. In `mergeInto` that would destroy values that are not read yet. Start from the **end**, where the free places are, and
write the biggest value first.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
