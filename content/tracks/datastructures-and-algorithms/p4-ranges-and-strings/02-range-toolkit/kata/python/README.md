# Range Toolkit (Python)

Four structures from the lesson, each for a different kind of range question. All ranges are
**half-open**: `[lo, hi)` holds the positions `lo` to `hi - 1`, and `lo == hi` is empty. Every
constructor **copies** its list, so later changes to the caller's list do not leak in.

```python
apply_range_adds(6, [(1, 4, 10), (3, 6, 5)])  # [0, 10, 10, 15, 5, 5]

f = Fenwick([3, 2, 4, 1, 5])
f.sum(0, 3)  # 9
f.add(3, 4)  # 3, 2, 4, 5, 5
f.first_reaching(10)  # 3: [0, 2] adds up to 9, [0, 3] to 14
f.first_reaching(9)  # 2

sparse = SparseMin([5, 2, 8, 2, 9, 1])
sparse.min(2, 6)  # 1
tree = MaxTree([5, 2, 8, 2, 9, 1])
tree.arg_max(0, 4)  # 2 (the 8)
```

`first_reaching(target)` returns the smallest position `p` such that the values of `[0, p]` add
up to at least `target`: the position where a running total first reaches the target.

## What to write

| Method | Does | Cost |
| --- | --- | --- |
| `apply_range_adds(n, updates)` | a list of `n` zeros after adding `delta` to every position of `[lo, hi)` for each update `(lo, hi, delta)` | O(n + updates) |
| `Fenwick(values)` | builds the tree | O(n) or O(n log n) |
| `len(f)`, `f[i]` | the number of values, the value at `i` | O(1) |
| `f.add(i, delta)`, `f[i] = value` | change one value | O(log n) |
| `sum(lo, hi)` | the sum of `[lo, hi)`, 0 when empty | O(log n) |
| `first_reaching(target)` | see above; -1 if the total is below `target` | O(log n) |
| `SparseMin(values)`, `min(lo, hi)` | the minimum of a range of a fixed array | O(n log n) build, **O(1)** query |
| `MaxTree(values)`, `tree[i] = value` | change one value | O(log n) |
| `max(lo, hi)`, `arg_max(lo, hi)` | the maximum of a range and its **first** position | O(log n) |

The structures work like small sequences, so `Fenwick` has `__len__`, `__getitem__` and
`__setitem__`.

## Errors

- An index outside the list, or a range with `lo < 0`, `hi > n` or `lo > hi`, raises
  `IndexError` (also for the ranges inside `apply_range_adds`). A negative index is an error
  too: it does not count from the end.
- `min`, `max` and `arg_max` of an empty range, a negative `n` in `apply_range_adds`, and a
  `first_reaching` target below 1 raise `ValueError`.
- `first_reaching` only makes sense when the running total never goes down, so it raises
  `RuntimeError` while any value is negative.

## How it is graded

The hidden tests compare every method with plain loops on hundreds of small random arrays (with
many ties and negative values), then time 50,000 range adds over 50,000 positions, 20,000
rounds of `add`, `sum` and `first_reaching` on 200,000 values, 200,000 `min` queries on 100,000
values and 20,000 rounds of updates and `arg_max` on 100,000 values. A loop over the range
fails all of them.

> Tip: `first_reaching` can binary search over `sum(0, p + 1)`, which costs O(log² n). The
> lesson's descent over powers of two does it in O(log n) by reading the Fenwick cells
> directly.
