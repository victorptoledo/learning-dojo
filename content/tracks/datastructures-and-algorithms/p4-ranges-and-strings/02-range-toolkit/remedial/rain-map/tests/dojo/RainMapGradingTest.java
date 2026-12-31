package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.Arrays;
import java.util.Random;
import org.junit.jupiter.api.Test;

class RainMapGradingTest {
    static long slow(int[][] rain, int top, int left, int bottom, int right) {
        long total = 0;
        for (int r = top; r < bottom; r++) {
            for (int c = left; c < right; c++) {
                total += rain[r][c];
            }
        }
        return total;
    }

    @Test
    void every_rectangle_of_small_maps() {
        Random random = new Random(13);
        for (int round = 0; round < 60; round++) {
            int[][] rain = new int[random.nextInt(1, 6)][random.nextInt(1, 6)];
            for (int[] row : rain) {
                Arrays.setAll(row, i -> random.nextInt(-3, 10));
            }
            var map = new RainMap(rain);
            int columns = rain[0].length;
            for (int top = 0; top <= rain.length; top++) {
                for (int bottom = top; bottom <= rain.length; bottom++) {
                    for (int left = 0; left <= columns; left++) {
                        for (int right = left; right <= columns; right++) {
                            assertEquals(slow(rain, top, left, bottom, right), map.total(top, left, bottom, right));
                        }
                    }
                }
            }
            for (int size = 1; size <= Math.min(rain.length, columns); size++) {
                int best = -1;
                long least = Long.MAX_VALUE;
                for (int at = 0; at < rain.length * columns; at++) {
                    int top = at / columns;
                    int left = at % columns;
                    if (top + size <= rain.length && left + size <= columns) {
                        long total = slow(rain, top, left, top + size, left + size);
                        if (total < least) {
                            least = total;
                            best = at;
                        }
                    }
                }
                assertEquals(best, map.driest(size));
            }
        }
    }

    @Test
    void rectangles_outside_are_refused() {
        var map = new RainMap(new int[2][3]);
        assertEquals(0, map.total(2, 3, 2, 3));
        int[][] wrong = {{-1, 0, 1, 1}, {0, -1, 1, 1}, {0, 0, 3, 1}, {0, 0, 1, 4}, {2, 0, 1, 1}, {0, 2, 1, 1}};
        for (int[] w : wrong) {
            assertThrows(IndexOutOfBoundsException.class, () -> map.total(w[0], w[1], w[2], w[3]), Arrays.toString(w));
        }
        assertThrows(IllegalArgumentException.class, () -> map.driest(0));
        assertThrows(IllegalArgumentException.class, () -> map.driest(3));
    }

    @Test
    void big_totals_and_a_copy() {
        int[][] rain = {{Integer.MAX_VALUE, Integer.MAX_VALUE}};
        var map = new RainMap(rain);
        rain[0][0] = 0;
        assertEquals(2L * Integer.MAX_VALUE, map.total(0, 0, 1, 2));
        assertEquals(0, new RainMap(new int[0][]).total(0, 0, 0, 0));
    }

    @Test
    void a_million_questions() {
        assertTimeoutPreemptively(Duration.ofSeconds(8), () -> {
            int[][] rain = new int[1000][1000];
            for (int[] row : rain) {
                Arrays.fill(row, 1);
            }
            var map = new RainMap(rain);
            for (int i = 0; i < 1_000_000; i++) {
                int corner = i % 400;
                long side = 1000 - 2L * corner;
                if (map.total(corner, corner, 1000 - corner, 1000 - corner) != side * side) {
                    throw new AssertionError("wrong total at corner " + corner);
                }
            }
            assertEquals(0, map.driest(500));
        });
    }
}
