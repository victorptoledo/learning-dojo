package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class RainMapTest {
    @Test
    void two_rectangles() {
        var map = new RainMap(new int[][] {{1, 2, 3}, {4, 5, 6}, {7, 8, 9}});
        assertEquals(12, map.total(0, 0, 2, 2));
        assertEquals(28, map.total(1, 1, 3, 3));
    }
}
