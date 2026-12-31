package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class WallBreakerTest {
    @Test
    void one_wall_in_the_way() {
        char[][] plan = {".#.".toCharArray(), ".#.".toCharArray(), ".#.".toCharArray()};
        assertEquals(1, WallBreaker.fewestWalls(plan));
    }
}
