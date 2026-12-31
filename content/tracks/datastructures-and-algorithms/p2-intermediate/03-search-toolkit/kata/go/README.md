# Search Toolkit (Go)

Six functions of the package `search` that practise binary search (on arrays and on the
answer), partitioning, merge sort and backtracking. Do not modify the slices you receive, and
do not use `sort.Search` or `slices.BinarySearch`: the point is to write the algorithms. The
hidden tests use large inputs under time limits, and some inputs are chosen to break the naive
version of each algorithm.

## `LowerBound(sorted []int, target int) int`

The first index `i` with `sorted[i] >= target`, or `Len(sorted)` if there is none. O(log n).

```text
[1, 3, 3, 3, 8], target 3 → 1     [1, 3, 8], target 4 → 2     [1, 3, 8], target 9 → 3
```

## `SearchRotated(rotated []int, target int) int`

`rotated` is an ascending array of **distinct** values rotated at an unknown point, such as
`[30, 40, 50, 10, 20]`. Return the index of `target`, or `-1`. O(log n): at every step one half
of the range is sorted, and you can tell which.

## `MinShipCapacity(weights []int, days int) (int, error)`

Packages must leave in order. Each day a ship takes the next packages as long as their total
weight fits its capacity. Return the **smallest capacity** that ships everything within `days`
days. `days < 1` returns an error; weights are positive.

```text
weights [3, 2, 2, 4, 1, 4], days 3 → 6      ([3, 2] [2, 4] [1, 4])
```

This is **binary search on the answer**: "can capacity c do it in `days`?" is false, false,
..., true, true as c grows, so search for the first true between `max(weights)` and
`sum(weights)`.

## `KthSmallest(values []int, k int) (int, error)`

The k-th smallest value (`k` from 1), for example the median. `k` outside `1..Len(values)`
returns an error. Use **quickselect** (average O(n)) on a copy: partition around a **random**
pivot into less / equal / greater and continue in one part. The hidden tests include sorted
arrays (a first-element pivot becomes O(n²)) and arrays of one repeated value (a two-way
partition becomes O(n²)).

## `CountInversions(values []int) int`

The number of pairs `i < j` with `values[i] > values[j]`: how far the array is from sorted. O(n
log n) with **merge sort**: when the merge takes an element from the right half, it jumps over
every element still waiting in the left half.

```text
[2, 4, 1, 3, 5] → 3     (2>1, 4>1, 4>3)
```

## `CombinationSum(candidates []int, target int) [][]int`

`candidates` are distinct positive values, each usable any number of times. Return every
combination that sums to `target`, each in non-decreasing order, the whole list in
lexicographic order. **Backtracking**: choose a value, recurse with the rest of the target,
undo.

```text
candidates [2, 3, 5], target 8 → [[2, 2, 2, 2], [2, 3, 3], [3, 5]]
```

> Tip: sort a copy of the candidates and stop the loop as soon as a candidate is larger than
> what is left of the target; that one test prunes most of the search tree.
