# Greedy and Bits Toolkit (Python)

Implement the seven functions of `greedy_bits.py`. Each one has a known algorithm that the
hidden tests can tell from a slower one: they check every answer against brute force on small
inputs and then run large inputs under a time limit.

## Greedy

| Method | Returns |
| --- | --- |
| `max_non_overlapping(intervals)` | the largest number of intervals that do not overlap. Intervals are pairs `(start, end)` and **half-open**, `[start, end)`, so `(1, 3)` and `(3, 5)` do not overlap. |
| `min_rooms(meetings)` | the fewest rooms that hold every meeting (half-open again: a room freed at 10 can be used by a meeting at 10). |
| `min_arrows(balloons)` | the fewest vertical arrows that burst every balloon. A balloon `(x1, x2)` is **closed**: an arrow at `x` bursts it when `x1 <= x <= x2`. |
| `remove_kDigits(number, k)` | the smallest number left after removing exactly `k` digits from `number`, without leading zeros, and `"0"` when nothing (or only zeros) is left. |

Intervals may be negative and as large as you like. An interval with `start >= end` (or a
balloon with `x1 > x2`), a `k` below 0 or above the length, or a `number` with anything but the
digits `0` to `9` raises `ValueError`. None of the functions changes the lists it receives.

## Bits

| Method | Returns |
| --- | --- |
| `single_number(values)` | the value that appears once, when every other value appears exactly twice; in O(n) time and O(1) extra space. |
| `next_same_bit_count(x)` | the smallest `int` greater than `x` with the same number of 1 bits (`0b0110` → `0b1001`), without a loop. `x` must be positive; otherwise `ValueError`. An `int` has no largest value, so there is always an answer. |
| `min_assignment_cost(cost)` | the cheapest way to give each of `n` workers exactly one of `n` jobs, where `cost[w][j]` is what worker `w` charges for job `j` (0 to 1,000,000). `n` is 0 to 16; an empty matrix costs 0. A matrix that is not square, or larger than 16, raises `ValueError`. |

```python
max_non_overlapping([(1, 3), (2, 4), (3, 5)])  # 2
min_arrows([(10, 16), (2, 8), (1, 6), (7, 12)])  # 2
remove_k_digits("1432219", 3)  # "1219"
next_same_bit_count(6)  # 9
```

There are 3 visible tests. The hidden ones include 100,000 intervals, a number of 400,000
digits and 16 workers.
