package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import org.junit.jupiter.api.Test;

class GreedyBitsGradingTest {
    private static final Duration LIMIT = Duration.ofSeconds(5);

    private static int[][] randomIntervals(Random random, int n, int span, boolean closed) {
        int[][] intervals = new int[n][];
        for (int i = 0; i < n; i++) {
            int start = random.nextInt(span) - span / 2;
            int length = random.nextInt(span / 3 + 1) + (closed ? 0 : 1);
            intervals[i] = new int[] {start, start + length};
        }
        return intervals;
    }

    private static boolean overlap(int[] a, int[] b, boolean closed) {
        return closed ? a[0] <= b[1] && b[0] <= a[1] : a[0] < b[1] && b[0] < a[1];
    }

    private static int bruteMaxNonOverlapping(int[][] intervals) {
        int n = intervals.length;
        int best = 0;
        for (int mask = 0; mask < (1 << n); mask++) {
            boolean ok = true;
            for (int i = 0; i < n && ok; i++) {
                for (int j = i + 1; j < n && ok; j++) {
                    if ((mask >> i & 1) == 1 && (mask >> j & 1) == 1 && overlap(intervals[i], intervals[j], false)) ok = false;
                }
            }
            if (ok) best = Math.max(best, Integer.bitCount(mask));
        }
        return best;
    }

    private static int bruteRooms(int[][] meetings) {
        int best = 0;
        for (int[] m : meetings) {
            int busy = 0;
            for (int[] other : meetings) if (other[0] <= m[0] && m[0] < other[1]) busy++;
            best = Math.max(best, busy);
        }
        return best;
    }

    private static int bruteArrows(int[][] balloons) {
        // the answer only needs arrows at balloon ends; try every subset of ends
        List<Integer> ends = new ArrayList<>();
        for (int[] b : balloons) ends.add(b[1]);
        int n = ends.size();
        int best = n;
        for (int mask = 0; mask < (1 << n); mask++) {
            if (Integer.bitCount(mask) >= best) continue;
            boolean all = true;
            for (int[] b : balloons) {
                boolean hit = false;
                for (int i = 0; i < n && !hit; i++) if ((mask >> i & 1) == 1 && b[0] <= ends.get(i) && ends.get(i) <= b[1]) hit = true;
                if (!hit) { all = false; break; }
            }
            if (all) best = Integer.bitCount(mask);
        }
        return best;
    }

    private static String bruteRemove(String number, int k) {
        int n = number.length();
        String best = null;
        for (int mask = 0; mask < (1 << n); mask++) {
            if (Integer.bitCount(mask) != k) continue;
            StringBuilder kept = new StringBuilder();
            for (int i = 0; i < n; i++) if ((mask >> i & 1) == 0) kept.append(number.charAt(i));
            String s = kept.toString().replaceFirst("^0+", "");
            if (s.isEmpty()) s = "0";
            if (best == null || s.length() < best.length() || (s.length() == best.length() && s.compareTo(best) < 0)) best = s;
        }
        return best;
    }

    private static int bruteAssignment(int[][] cost, int worker, int used) {
        int n = cost.length;
        if (worker == n) return 0;
        int best = Integer.MAX_VALUE;
        for (int job = 0; job < n; job++) {
            if ((used >> job & 1) == 0) best = Math.min(best, cost[worker][job] + bruteAssignment(cost, worker + 1, used | 1 << job));
        }
        return best;
    }

    @Test
    void max_non_overlapping_matches_brute_force() {
        Random random = new Random(11);
        for (int round = 0; round < 2000; round++) {
            int[][] intervals = randomIntervals(random, random.nextInt(11), 20, false);
            assertEquals(bruteMaxNonOverlapping(intervals), GreedyBits.maxNonOverlapping(intervals));
        }
        assertEquals(0, GreedyBits.maxNonOverlapping(new int[0][]));
        assertEquals(3, GreedyBits.maxNonOverlapping(new int[][] {{1, 2}, {2, 3}, {3, 4}}));
        assertEquals(2, GreedyBits.maxNonOverlapping(new int[][] {{Integer.MIN_VALUE, 0}, {0, Integer.MAX_VALUE}}));
    }

    @Test
    void min_rooms_matches_brute_force() {
        Random random = new Random(12);
        for (int round = 0; round < 2000; round++) {
            int[][] meetings = randomIntervals(random, random.nextInt(12), 30, false);
            assertEquals(bruteRooms(meetings), GreedyBits.minRooms(meetings));
        }
        assertEquals(0, GreedyBits.minRooms(new int[0][]));
        assertEquals(1, GreedyBits.minRooms(new int[][] {{9, 10}, {10, 11}, {8, 9}}));
    }

    @Test
    void min_arrows_matches_brute_force() {
        Random random = new Random(13);
        for (int round = 0; round < 2000; round++) {
            int[][] balloons = randomIntervals(random, random.nextInt(11), 20, true);
            assertEquals(bruteArrows(balloons), GreedyBits.minArrows(balloons));
        }
        assertEquals(1, GreedyBits.minArrows(new int[][] {{1, 2}, {2, 3}}));
        assertEquals(2, GreedyBits.minArrows(new int[][] {{Integer.MIN_VALUE, Integer.MIN_VALUE}, {Integer.MAX_VALUE, Integer.MAX_VALUE}}));
    }

    @Test
    void remove_k_digits_matches_brute_force() {
        Random random = new Random(14);
        for (int round = 0; round < 1500; round++) {
            int n = 1 + random.nextInt(10);
            StringBuilder s = new StringBuilder();
            for (int i = 0; i < n; i++) s.append((char) ('0' + random.nextInt(random.nextBoolean() ? 3 : 10)));
            int k = random.nextInt(n + 1);
            assertEquals(bruteRemove(s.toString(), k), GreedyBits.removeKDigits(s.toString(), k), s + " k=" + k);
        }
        assertEquals("0", GreedyBits.removeKDigits("", 0));
        assertEquals("12345", GreedyBits.removeKDigits("12345", 0));
        assertEquals("0", GreedyBits.removeKDigits("100", 1));
    }

    @Test
    void single_number_and_next_same_bit_count() {
        Random random = new Random(15);
        for (int round = 0; round < 500; round++) {
            int n = random.nextInt(50);
            int single = random.nextInt();
            List<Integer> values = new ArrayList<>(List.of(single));
            for (int i = 0; i < n; i++) {
                int v = random.nextInt(1000) - 500;
                if (v == single) continue;
                values.add(v);
                values.add(v);
            }
            java.util.Collections.shuffle(values, random);
            assertEquals(single, GreedyBits.singleNumber(values.stream().mapToInt(Integer::intValue).toArray()));
        }
        for (long x = 1; x < 5000; x++) {
            long expected = x + 1;
            while (Long.bitCount(expected) != Long.bitCount(x)) expected++;
            assertEquals(expected, GreedyBits.nextSameBitCount(x), "x=" + x);
        }
        assertEquals(0x5FFF_FFFF_FFFF_FFFFL, GreedyBits.nextSameBitCount(0x3FFF_FFFF_FFFF_FFFFL));
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.nextSameBitCount(Long.MAX_VALUE ^ 1L));
        assertEquals(0x4000_0000_0000_0000L, GreedyBits.nextSameBitCount(0x2000_0000_0000_0000L));
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.nextSameBitCount(Long.MAX_VALUE));
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.nextSameBitCount(0x4000_0000_0000_0000L));
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.nextSameBitCount(0));
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.nextSameBitCount(-8));
    }

    @Test
    void assignment_matches_brute_force() {
        Random random = new Random(16);
        for (int round = 0; round < 300; round++) {
            int n = random.nextInt(8);
            int[][] cost = new int[n][n];
            for (int[] row : cost) for (int j = 0; j < n; j++) row[j] = random.nextInt(random.nextBoolean() ? 10 : 1_000_001);
            assertEquals(n == 0 ? 0 : bruteAssignment(cost, 0, 0), GreedyBits.minAssignmentCost(cost));
        }
    }

    @Test
    void rejects_bad_arguments() {
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.maxNonOverlapping(null));
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.maxNonOverlapping(new int[][] {{3, 3}}));
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.minRooms(new int[][] {{5, 1}}));
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.minArrows(new int[][] {{2, 1}}));
        assertEquals(1, GreedyBits.minArrows(new int[][] {{4, 4}}));
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.removeKDigits("12a", 1));
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.removeKDigits("12", 3));
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.removeKDigits("12", -1));
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.removeKDigits(null, 0));
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.minAssignmentCost(new int[][] {{1, 2}}));
        assertThrows(IllegalArgumentException.class, () -> GreedyBits.minAssignmentCost(new int[17][17]));
        assertEquals(0, GreedyBits.minAssignmentCost(new int[0][]));
    }

    @Test
    void does_not_change_its_arguments() {
        int[][] intervals = {{5, 9}, {1, 3}, {2, 6}};
        int[][] copy = {{5, 9}, {1, 3}, {2, 6}};
        GreedyBits.maxNonOverlapping(intervals);
        GreedyBits.minRooms(intervals);
        GreedyBits.minArrows(intervals);
        for (int i = 0; i < copy.length; i++) assertArrayEquals(copy[i], intervals[i]);
    }

    @Test
    void large_intervals_and_digits_run_in_n_log_n() {
        Random random = new Random(17);
        int[][] intervals = randomIntervals(random, 400_000, 2_000_000_000, false);
        StringBuilder digits = new StringBuilder();
        for (int i = 0; i < 400_000; i++) digits.append((char) ('0' + random.nextInt(10)));
        String number = digits.toString();
        assertTimeoutPreemptively(LIMIT, () -> {
            GreedyBits.maxNonOverlapping(intervals);
            GreedyBits.minRooms(intervals);
            GreedyBits.minArrows(intervals);
            String rest = GreedyBits.removeKDigits(number, 200_000);
            assertEquals(true, rest.length() <= 200_000);
        });
    }

    @Test
    void sixteen_workers_need_a_dp_over_subsets() {
        Random random = new Random(18);
        int[][] cost = new int[16][16];
        for (int[] row : cost) for (int j = 0; j < 16; j++) row[j] = 1 + random.nextInt(1_000_000);
        int[][] diagonal = new int[16][16];
        for (int i = 0; i < 16; i++) for (int j = 0; j < 16; j++) diagonal[i][j] = i == j ? 0 : 1_000_000;
        assertTimeoutPreemptively(LIMIT, () -> {
            assertEquals(0, GreedyBits.minAssignmentCost(diagonal));
            int answer = GreedyBits.minAssignmentCost(cost);
            assertEquals(true, answer > 0 && answer < 16_000_000);
        });
    }
}
