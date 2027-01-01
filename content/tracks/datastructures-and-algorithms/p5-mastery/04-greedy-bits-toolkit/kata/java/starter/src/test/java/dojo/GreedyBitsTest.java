package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class GreedyBitsTest {
    @Test
    void intervals() {
        assertEquals(2, GreedyBits.maxNonOverlapping(new int[][] {{1, 3}, {2, 4}, {3, 5}}));
        assertEquals(2, GreedyBits.minRooms(new int[][] {{0, 30}, {5, 10}, {15, 20}}));
        assertEquals(2, GreedyBits.minArrows(new int[][] {{10, 16}, {2, 8}, {1, 6}, {7, 12}}));
    }

    @Test
    void digits() {
        assertEquals("1219", GreedyBits.removeKDigits("1432219", 3));
        assertEquals("200", GreedyBits.removeKDigits("10200", 1));
        assertEquals("0", GreedyBits.removeKDigits("10", 2));
    }

    @Test
    void bits() {
        assertEquals(4, GreedyBits.singleNumber(new int[] {4, 1, 2, 1, 2}));
        assertEquals(9, GreedyBits.nextSameBitCount(6));
        assertEquals(9, GreedyBits.minAssignmentCost(new int[][] {{9, 2, 7}, {6, 4, 3}, {5, 8, 1}}));
    }
}
