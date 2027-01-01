# Greedy and Bits Toolkit (TypeScript)

Implement the seven functions of `greedyBits.ts`. Each one has a known algorithm that the
hidden tests can tell from a slower one: they check every answer against brute force on small
inputs and then run large inputs under a time limit.

## Greedy

| Method | Returns |
| --- | --- |
| `maxNonOverlapping(intervals)` | the largest number of intervals that do not overlap. Intervals are pairs `[start, end]` and **half-open**, so `[1, 3]` and `[3, 5]` do not overlap. |
| `minRooms(meetings)` | the fewest rooms that hold every meeting (half-open again: a room freed at 10 can be used by a meeting at 10). |
| `minArrows(balloons)` | the fewest vertical arrows that burst every balloon. A balloon `[x1, x2]` is **closed**: an arrow at `x` bursts it when `x1 <= x <= x2`. |
| `removeKDigits(number, k)` | the smallest number left after removing exactly `k` digits from `number`, without leading zeros, and `"0"` when nothing (or only zeros) is left. |

Intervals may be negative. An interval with `start >= end` (or a balloon with `x1 > x2`), a `k`
below 0 or above the length, or a `number` with anything but the digits `0` to `9` throws
`RangeError`. None of the functions changes the arrays it receives.

## Bits

| Method | Returns |
| --- | --- |
| `singleNumber(values)` | the value (a 32-bit integer) that appears once, when every other value appears exactly twice; in O(n) time and O(1) extra space. |
| `nextSameBitCount(x)` | the smallest integer greater than `x` with the same number of 1 bits (`0b0110` → `0b1001`). `x` must be an integer from 1 to 2^32 - 1 and so must the answer; otherwise `RangeError`. Bitwise operators give **signed** 32-bit results: `>>> 0` makes them unsigned. |
| `minAssignmentCost(cost)` | the cheapest way to give each of `n` workers exactly one of `n` jobs, where `cost[w][j]` is what worker `w` charges for job `j` (0 to 1,000,000). `n` is 0 to 16; an empty matrix costs 0. A matrix that is not square, or larger than 16, throws `RangeError`. |

```ts
maxNonOverlapping([[1, 3], [2, 4], [3, 5]]); // 2
minArrows([[10, 16], [2, 8], [1, 6], [7, 12]]); // 2
removeKDigits("1432219", 3); // "1219"
nextSameBitCount(6); // 9
```

There are 3 visible tests. The hidden ones include 400,000 intervals, a number of 400,000
digits and 16 workers.
