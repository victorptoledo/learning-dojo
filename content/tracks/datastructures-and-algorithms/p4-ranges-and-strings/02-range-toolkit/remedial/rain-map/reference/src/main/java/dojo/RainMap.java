package dojo;

import java.util.Objects;

/** Totals of rectangles on a map that does not change. */
public class RainMap {
    private final int rows;
    private final int columns;
    private final long[][] sum;

    public RainMap(int[][] rain) {
        rows = rain.length;
        columns = rows == 0 ? 0 : rain[0].length;
        sum = new long[rows + 1][columns + 1];
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < columns; c++) {
                sum[r + 1][c + 1] = rain[r][c] + sum[r][c + 1] + sum[r + 1][c] - sum[r][c];
            }
        }
    }

    /** The total of the rows top … bottom - 1 and the columns left … right - 1. */
    public long total(int top, int left, int bottom, int right) {
        Objects.checkFromToIndex(top, bottom, rows);
        Objects.checkFromToIndex(left, right, columns);
        return sum[bottom][right] - sum[top][right] - sum[bottom][left] + sum[top][left];
    }

    /** The first square with the smallest total, as top * columns + left. */
    public int driest(int size) {
        if (size < 1 || size > rows || size > columns) {
            throw new IllegalArgumentException("size " + size);
        }
        long least = Long.MAX_VALUE;
        int first = -1;
        for (int top = 0; top + size <= rows; top++) {
            for (int left = 0; left + size <= columns; left++) {
                long total = total(top, left, top + size, left + size);
                if (total < least) {
                    least = total;
                    first = top * columns + left;
                }
            }
        }
        return first;
    }
}
