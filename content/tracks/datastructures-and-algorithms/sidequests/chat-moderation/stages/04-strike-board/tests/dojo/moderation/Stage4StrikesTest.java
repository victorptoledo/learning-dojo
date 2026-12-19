package dojo.moderation;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.Arrays;
import java.util.Random;
import org.junit.jupiter.api.Test;

class Stage4StrikesTest {

    @Test
    void addResetAndAsk() {
        StrikeBoard board = new StrikeBoard(8);
        assertEquals(8, board.users());
        board.addStrikes(2, 6, 3);   // [0 0 3 3 3 3 0 0]
        board.addStrikes(4, 8, 2);   // [0 0 3 3 5 5 2 2]
        assertEquals(5, board.max(0, 8));
        assertEquals(3, board.max(0, 4));
        assertEquals(2, board.get(7));
        assertEquals(4, board.firstAtLeast(0, 4));
        assertEquals(2, board.firstAtLeast(0, 3));
        assertEquals(6, board.firstAtLeast(6, 1));
        assertEquals(-1, board.firstAtLeast(0, 6));
        board.reset(3, 5);           // [0 0 3 0 0 5 2 2]
        assertEquals(3, board.max(0, 5));
        assertEquals(5, board.firstAtLeast(3, 4));
        board.addStrikes(0, 8, -1);  // [-1 -1 2 -1 -1 4 1 1]
        assertEquals(-1, board.max(3, 5));
        assertEquals(-1, board.get(0));
        board.reset(0, 8);
        assertEquals(0, board.max(0, 8));
        board.addStrikes(1, 2, 7);
        assertEquals(1, board.firstAtLeast(0, 7));
    }

    @Test
    void emptyRangesChangeNothingAndBadRangesThrow() {
        StrikeBoard board = new StrikeBoard(3);
        board.addStrikes(1, 1, 5);
        board.reset(2, 2);
        assertEquals(0, board.max(0, 3));
        assertEquals(-1, board.firstAtLeast(3, 0));
        assertThrows(IllegalArgumentException.class, () -> board.max(1, 1));
        assertThrows(IndexOutOfBoundsException.class, () -> board.addStrikes(-1, 2, 1));
        assertThrows(IndexOutOfBoundsException.class, () -> board.max(0, 4));
        assertThrows(IndexOutOfBoundsException.class, () -> board.reset(2, 1));
        assertThrows(IndexOutOfBoundsException.class, () -> board.get(3));
        assertThrows(IndexOutOfBoundsException.class, () -> board.firstAtLeast(4, 0));
        assertThrows(IllegalArgumentException.class, () -> new StrikeBoard(0));
    }

    @Test
    void matchesAnArrayOnRandomOperations() {
        Random random = new Random(13);
        for (int run = 0; run < 200; run++) {
            int n = random.nextInt(1, 40);
            StrikeBoard board = new StrikeBoard(n);
            long[] slow = new long[n];
            for (int op = 0; op < 200; op++) {
                int lo = random.nextInt(n + 1);
                int hi = random.nextInt(lo, n + 1);
                switch (random.nextInt(5)) {
                    case 0, 1 -> {
                        long k = random.nextInt(-5, 10);
                        board.addStrikes(lo, hi, k);
                        for (int i = lo; i < hi; i++) {
                            slow[i] += k;
                        }
                    }
                    case 2 -> {
                        board.reset(lo, hi);
                        Arrays.fill(slow, lo, hi, 0);
                    }
                    case 3 -> {
                        if (lo < hi) {
                            long expected = Long.MIN_VALUE;
                            for (int i = lo; i < hi; i++) {
                                expected = Math.max(expected, slow[i]);
                            }
                            assertEquals(expected, board.max(lo, hi));
                        }
                    }
                    default -> {
                        long threshold = random.nextInt(-3, 15);
                        int expected = -1;
                        for (int i = lo; i < n; i++) {
                            if (slow[i] >= threshold) {
                                expected = i;
                                break;
                            }
                        }
                        assertEquals(expected, board.firstAtLeast(lo, threshold));
                    }
                }
            }
            for (int i = 0; i < n; i++) {
                assertEquals(slow[i], board.get(i));
            }
        }
    }

    @Test
    void everyOperationIsLogarithmic() {
        int n = 1_000_000;
        StrikeBoard board = new StrikeBoard(n);
        Random random = new Random(1);
        assertTimeoutPreemptively(Duration.ofSeconds(6), () -> {
            for (int op = 0; op < 300_000; op++) {
                int lo = random.nextInt(n);
                int hi = random.nextInt(lo, n) + 1;
                switch (op % 4) {
                    case 0 -> board.addStrikes(lo, hi, 1);
                    case 1 -> board.max(lo, hi);
                    case 2 -> board.firstAtLeast(lo, 3);
                    default -> {
                        if (op % 40 == 3) {
                            board.reset(lo, hi);
                        }
                    }
                }
            }
        });
        board.reset(0, n);
        board.addStrikes(n - 1, n, 9);
        assertEquals(n - 1, board.firstAtLeast(0, 9));
    }
}
