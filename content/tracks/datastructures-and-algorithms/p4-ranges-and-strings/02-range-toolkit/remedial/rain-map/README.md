# The Rain Map

Practice for *Range Toolkit*. A map says how much rain fell in each square of a country. People draw rectangles on it and ask for the total. Write `RainMap` with **prefix sums in two dimensions**.

```java
var map = new RainMap(new int[][] {
    {1, 2, 3},
    {4, 5, 6},
    {7, 8, 9},
});
map.total(0, 0, 2, 2);   // 12 = 1 + 2 + 4 + 5
map.total(1, 1, 3, 3);   // 28 = 5 + 6 + 8 + 9
```

- **`new RainMap(int[][] rain)`** prepares the map in O(cells). All rows have the same length. Later changes of the array do not change the map.
- **`long total(int top, int left, int bottom, int right)`** is the sum of the rows `top … bottom - 1` and the columns `left … right - 1`, in **O(1)**. An empty rectangle has the total 0. A rectangle outside the map, or with `top > bottom` or `left > right`, throws
  `IndexOutOfBoundsException`.
- **`int driest(int size)`**: the smallest total of a square with `size` rows and columns, as an `int` index: `top * columns + left` of the first such square, row by row. A size below 1, or bigger than the map, throws `IllegalArgumentException`.

Let `sum[r][c]` be the total of the first `r` rows and the first `c` columns, so the table has one row and one column more than the map. Draw a rectangle on paper: which corners do you add, and which one did you take away twice?

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
