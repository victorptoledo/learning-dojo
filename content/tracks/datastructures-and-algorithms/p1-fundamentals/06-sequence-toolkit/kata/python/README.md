# Sequence Toolkit (Python)

Implement the six functions of `sequences.py`. Each must run in **O(n)** (amortised): the
hidden tests use inputs of 200,000 elements under a time limit that a nested loop cannot meet.

## `pair_with_sum(ordered, target) -> tuple[int, int] | None`

`ordered` is in non-decreasing order. Return the indexes `(i, j)` with `i < j` and
`ordered[i] + ordered[j] == target`, choosing the **smallest `i`** that has a partner and, for
that `i`, the **largest `j`**. Return `None` when there is no pair.

```text
pair_with_sum([1, 2, 4, 4, 7, 11], 8)  →  (0, 4)   (1 + 7; 4 + 4 also sums to 8 but has a larger i)
```

Two pointers starting at both ends find exactly this pair: they meet the outermost pair first.

## `longest_unique_run(text: str) -> int`

The length of the longest substring with no repeated character. `""` gives 0.

```text
"abcabcbb" → 3 ("abc")      "pwwkew" → 3 ("wke")      "aaaa" → 1
```

## `next_greater(values) -> list[int]`

For every index, the first value **to its right** that is strictly greater, or `-1`.

```text
[2, 1, 2, 4, 3] → [4, 2, 4, -1, -1]
```

## `balanced(text: str) -> bool`

Whether the brackets `()`, `[]` and `{}` in the text are balanced and properly nested. Every
other character is ignored.

```text
"f(a[i]) { return; }" → true      "([)]" → false      "((" → false      "" → true
```

## `count_subarrays_with_sum(values, k) -> int`

How many contiguous, non-empty subarrays sum to exactly `k`. Values can be negative or zero.

```text
[1, 1, 1], k = 2 → 2      [3, -3, 3, -3], k = 0 → 4
```

## `shortest_window_with_sum(positives, at_least) -> int`

All values are positive. The length of the shortest contiguous subarray whose sum is **at
least** `at_least`, or `0` if none.

```text
[2, 3, 1, 2, 4, 3], at_least = 7 → 2   ([4, 3])
```

> Tip: a `list` is a good stack (`append`, `pop`, `[-1]`): both ends of the work happen at its
> end. As a queue it is slow, because `pop(0)` shifts every element.
