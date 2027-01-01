# Greedy and Bits Toolkit

Implement the seven static methods of `GreedyBits`. Each one has a known algorithm that the
hidden tests can tell from a slower one: they check every answer against brute force on small
inputs and then run large inputs under a time limit.

## Greedy

| Method | Returns |
| --- | --- |
| `int maxNonOverlapping(int[][] intervals)` | the largest number of intervals that do not overlap. Intervals are `{start, end}` and **half-open**, `[start, end)`, so `{1, 3}` and `{3, 5}` do not overlap. |
| `int minRooms(int[][] meetings)` | the fewest rooms that hold every meeting (`[start, end)` again: a room freed at 10 can be used by a meeting at 10). |
| `int minArrows(int[][] balloons)` | the fewest vertical arrows that burst every balloon. A balloon `{x1, x2}` is **closed**: an arrow at `x` bursts it when `x1 <= x <= x2`. |
| `String removeKDigits(String number, int k)` | the smallest number left after removing exactly `k` digits from `number`, without leading zeros, and `"0"` when nothing (or only zeros) is left. |

Intervals use the whole `int` range, including negative values. An interval with `start >= end`
(or a balloon with `x1 > x2`), a `null` argument, a `k` below 0 or above the length, or a
`number` that is not all digits throws `IllegalArgumentException`. None of the methods changes
the arrays it receives.

## Bits

| Method | Returns |
| --- | --- |
| `int singleNumber(int[] values)` | the value that appears once, when every other value appears exactly twice; in O(n) time and O(1) extra space. |
| `long nextSameBitCount(long x)` | the smallest `long` greater than `x` with the same number of 1 bits (`0b0110` → `0b1001`). `x` must be positive and the answer must fit in a positive `long`; otherwise `IllegalArgumentException`. |
| `int minAssignmentCost(int[][] cost)` | the cheapest way to give each of `n` workers exactly one of `n` jobs, where `cost[w][j]` is what worker `w` charges for job `j` (0 to 1,000,000). `n` is 0 to 16; an empty matrix costs 0. A matrix that is not square, or larger than 16, throws `IllegalArgumentException`. |

```java
GreedyBits.maxNonOverlapping(new int[][] {{1, 3}, {2, 4}, {3, 5}});   // 2
GreedyBits.minArrows(new int[][] {{10, 16}, {2, 8}, {1, 6}, {7, 12}}); // 2
GreedyBits.removeKDigits("1432219", 3);                                // "1219"
GreedyBits.nextSameBitCount(6);                                        // 9
```

There are 3 tests in `src/test/java` and 10 hidden ones.
