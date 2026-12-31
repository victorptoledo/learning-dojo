# Loop Order

Practice for *Cache Simulator*. Two programs read every number of a table once. One goes row by row, the other column by column. The second one can be ten times slower. This kata shows you why, without a stopwatch: you **count the misses**.

The table has `rows` × `cols` numbers of 8 bytes, stored row after row: number `(r, c)` starts at byte `(r * cols + c) * 8`. The cache is **direct-mapped**: it has `lines` lines of `line_size` bytes, and the block `address / line_size` has exactly one place, `block % lines`. At the start it is empty.

Write three orders that visit every cell once, and a counter:

| Function | Returns |
| --- | --- |
| `by_rows(rows, cols)` | `(0,0) (0,1) (0,2) … (1,0) …` |
| `by_cols(rows, cols)` | `(0,0) (1,0) (2,0) … (0,1) …` |
| `by_blocks(rows, cols, side)` | square tiles of `side` × `side`: tile after tile from left to right, then the next row of tiles; row by row inside a tile. Tiles at the edge can be smaller |
| `misses(order, cols, lines, line_size)` | how many of these visits do not find their block in the cache |

And one that puts it to use: **`copy_misses(order, rows, cols, lines, line_size)`** counts a *transpose*, `b[c][r] = a[r][c]`. For every cell of the order, it reads `a` at `(r, c)` and then writes `b` at `(c, r)`. `b` has `cols` rows and `rows` columns and starts in memory right after `a`. A write loads the block
like a read. For a transpose neither rows nor columns are good: one of the tables always has the wrong direction. Tiles save it.

You can expect `side`, `lines` and `line_size` to be at least 1, and `line_size` to be a multiple of 8.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
