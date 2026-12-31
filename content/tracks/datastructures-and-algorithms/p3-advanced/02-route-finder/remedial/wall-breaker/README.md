# The Wall Breaker

Practice for *Route Finder*. A robot goes from the top left corner of a building to the bottom right corner. It can walk through free cells (`.`) and break walls (`#`), but a drill is expensive. Write
**`int fewestWalls(char[][] plan)`** in `WallBreaker`: the smallest number of walls that it has to break.

```text
.#.
.#.
.#.   → 1
```

- The robot moves up, down, left and right. The first and the last cell count too, when they are walls.
- A plan has at least one cell, and all rows have the same length. Do not change it.

A step into a free cell costs `0`, a step into a wall costs `1`. Plain breadth-first search is wrong here, because it counts steps, and Dijkstra is right but does more than you need. With costs of only 0 and 1, use a **deque**:

- a cell that you reach for **0** goes to the **front**: it is as near as the cell you came from;
- a cell that you reach for **1** goes to the **back**.

The deque is then always sorted by cost, without a heap. This is called **0-1 BFS** and needs O(cells) time. A cell can get in more than once: only go on from it when the new cost is **better** than the one you know.

Also write **`List<int[]> route(char[][] plan)`**: the cells `{row, column}` of one route with that number of walls, from the first cell to the last one.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
