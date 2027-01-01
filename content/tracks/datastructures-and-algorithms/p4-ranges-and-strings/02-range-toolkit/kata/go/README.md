# Range Toolkit (Go)

Four structures from the lesson, each for a different kind of range question. All ranges are
**half-open**: `[lo, hi)` holds the positions `lo` to `hi - 1`, and `lo == hi` is empty. Every
constructor **copies** its slice, so later changes to the caller's slice do not leak in.

```go
ranges.ApplyAdds(6, []ranges.Update{{1, 4, 10}, {3, 6, 5}})  // [0 10 10 15 5 5]

f := ranges.NewFenwick([]int{3, 2, 4, 1, 5})
f.Sum(0, 3)          // 9
f.Add(3, 4)          // 3, 2, 4, 5, 5
f.FirstReaching(10)  // 3: [0, 2] adds up to 9, [0, 3] to 14
f.FirstReaching(9)   // 2

sparse := ranges.NewSparseMin([]int{5, 2, 8, 2, 9, 1})
sparse.Min(2, 6)     // 1
tree := ranges.NewMaxTree([]int{5, 2, 8, 2, 9, 1})
tree.ArgMax(0, 4)    // 2 (the 8)
```

`FirstReaching(target)` returns the smallest position `p` such that the values of `[0, p]` add
up to at least `target`: the position where a running total first reaches the target.

## What to write

| Method | Does | Cost |
| --- | --- | --- |
| `ApplyAdds(n, updates)` | a slice of `n` zeros after adding `Delta` to every position of `[Lo, Hi)` for each `Update` (given) | O(n + updates) |
| `NewFenwick(values)` | builds the tree | O(n) or O(n log n) |
| `Len()`, `Get(i)` | the number of values, the value at `i` | O(1) |
| `Add(i, delta)`, `Set(i, value)` | change one value | O(log n) |
| `Sum(lo, hi)` | the sum of `[lo, hi)`, 0 when empty | O(log n) |
| `FirstReaching(target)` | see above; -1 if the total is below `target` | O(log n) |
| `NewSparseMin(values)`, `Min(lo, hi)` | the minimum of a range of a fixed array | O(n log n) build, **O(1)** query |
| `NewMaxTree(values)`, `Set(i, value)` | change one value | O(log n) |
| `Max(lo, hi)`, `ArgMax(lo, hi)` | the maximum of a range and its **first** position | O(log n) |

Values and sums are `int`, which has 64 bits on every machine you are likely to use.

## Errors

- Wrong use is a bug in the caller, so it **panics**, as a slice does: an index outside the
  slice, or a range with `lo < 0`, `hi > n` or `lo > hi` (also for the ranges of the updates).
- `Min`, `Max` and `ArgMax` of an empty range, a negative `n`, and a `FirstReaching` target
  below 1 panic too.
- `FirstReaching` only makes sense when the running total never goes down, so it panics while
  any value is negative.

## How it is graded

The hidden tests compare every method with plain loops on hundreds of small random arrays (with
many ties and negative values), then time 300,000 range adds over 300,000 positions, 400,000
rounds of `Add`, `Sum` and `FirstReaching` on a million values, 2 million `Min` queries on half
a million values and 500,000 rounds of `Set` and `ArgMax` on half a million values. A loop over
the range fails all of them.

> Tip: `FirstReaching` can binary search over `Sum(0, p + 1)`, which costs O(log² n). The
> lesson's descent over powers of two does it in O(log n) by reading the Fenwick cells
> directly.
