package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class IslandsTest {
    @Test
    void three_islands() {
        char[][] map = {"##..#".toCharArray(), "#...#".toCharArray(), "..#..".toCharArray()};
        assertEquals(List.of(3, 2, 1), Islands.sizes(map));
    }
}
