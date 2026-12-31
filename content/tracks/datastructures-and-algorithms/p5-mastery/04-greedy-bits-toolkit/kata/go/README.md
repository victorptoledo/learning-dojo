# Greedy and Bits Toolkit (Go)

Implement the seven functions of the package `greedybits`. Each one has a known algorithm that
the hidden tests can tell from a slower one: they check every answer against brute force on
small inputs and then run large inputs under a time limit.

## Greedy

| Method | Returns |
| --- | --- |
| `MaxNonOverlapping(intervals)` | the largest number of intervals that do not overlap. An `Interval` (given) is **half-open**, `[Start, End)`, so `{1, 3}` and `{3, 5}` do not overlap. |
| `MinRooms(meetings)` | the fewest rooms that hold every meeting (half-open again: a room freed at 10 can be used by a meeting at 10). |
| `MinArrows(balloons)` | the fewest vertical arrows that burst every balloon. A balloon is an `Interval` too, but **closed**: an arrow at `x` bursts it when `Start <= x <= End`. |
| `RemoveKDigits(number, k)` | the smallest number left after removing exactly `k` digits from `number`, without leading zeros, and `"0"` when nothing (or only zeros) is left. |

Intervals use the whole `int` range, including negative values. An interval with `Start >= End`
(or a balloon with `Start > End`), a `k` below 0 or above the length, or a `number` with
anything but the digits `0` to `9` is an error: every function except `SingleNumber` returns an
`error` too. None of the functions changes the slices it receives.

## Bits

| Method | Returns |
| --- | --- |
| `SingleNumber(values)` | the value that appears once, when every other value appears exactly twice; in O(n) time and O(1) extra space. |
| `NextSameBitCount(x)` | the smallest `int` greater than `x` with the same number of 1 bits (`0b0110` → `0b1001`). `x` must be positive and the answer must fit in an `int` (64 bits); otherwise an error. |
| `MinAssignmentCost(cost)` | the cheapest way to give each of `n` workers exactly one of `n` jobs, where `cost[w][j]` is what worker `w` charges for job `j` (0 to 1,000,000). `n` is 0 to 16; an empty matrix costs 0. A matrix that is not square, or larger than 16, is an error. |

```go
greedybits.MaxNonOverlapping([]greedybits.Interval{{1, 3}, {2, 4}, {3, 5}})        // 2
greedybits.MinArrows([]greedybits.Interval{{10, 16}, {2, 8}, {1, 6}, {7, 12}})     // 2
greedybits.RemoveKDigits("1432219", 3)                                             // "1219"
greedybits.NextSameBitCount(6)                                                     // 9
```

There are 3 visible tests. The hidden ones include 400,000 intervals, a number of 400,000
digits and 16 workers.
