# Count the Islands

Practice for *Checkpoint 2*. A satellite sends a map: `#` is land and `.` is water. Land cells that touch up, down, left or right belong to the same island. Corners do not count.

```text
##..#
#...#
..#..      → 3 islands, with the sizes 3, 2 and 1
```

Write two methods of `Islands`. All rows have the same length, and a map can have no rows. Do not change the array you get.

- **`List<Integer> sizes(char[][] map)`**: the sizes of all islands, the biggest first.
- **`int farthest(char[][] map)`**: the biggest distance from a water cell to the nearest land, in steps up, down, left or right (over water). `0` when there is no water, and `-1` when there is no land.

For `sizes`, look at each cell once. When you find land that you did not visit, visit its whole island. One island can have millions of cells, and a method that calls itself for every cell ends with a `StackOverflowError`. Use an `ArrayDeque`. Mark a cell when you
**put it in**, not when you take it out: otherwise it gets in several times.

For `farthest`, do not start one search for each water cell. Start **one** breadth-first search with all land cells in the queue at the same time. The last cell that it reaches is the answer.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
