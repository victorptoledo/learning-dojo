package dojo;

import java.util.Arrays;
import java.util.Comparator;

/** Greedy algorithms that sort on the right key, and tricks that treat ints as sets of bits. */
public final class GreedyBits {
    private GreedyBits() {}

    /** The most half-open intervals {start, end} that do not overlap. */
    public static int maxNonOverlapping(int[][] intervals) {
        int[][] sorted = copy(intervals, false);
        Arrays.sort(sorted, Comparator.comparingInt(i -> i[1]));
        int count = 0;
        long lastEnd = Long.MIN_VALUE;
        for (int[] interval : sorted) {
            if (interval[0] >= lastEnd) {
                count++;
                lastEnd = interval[1];
            }
        }
        return count;
    }

    /** The fewest rooms that hold every half-open meeting {start, end}. */
    public static int minRooms(int[][] meetings) {
        int[][] checked = copy(meetings, false);
        int n = checked.length;
        int[] starts = new int[n];
        int[] ends = new int[n];
        for (int i = 0; i < n; i++) {
            starts[i] = checked[i][0];
            ends[i] = checked[i][1];
        }
        Arrays.sort(starts);
        Arrays.sort(ends);
        int rooms = 0;
        int busy = 0;
        int e = 0;
        for (int s = 0; s < n; s++) {
            while (ends[e] <= starts[s]) {
                e++;
                busy--;
            }
            busy++;
            rooms = Math.max(rooms, busy);
        }
        return rooms;
    }

    /** The fewest arrows that burst every closed balloon {x1, x2}. */
    public static int minArrows(int[][] balloons) {
        int[][] sorted = copy(balloons, true);
        Arrays.sort(sorted, Comparator.comparingInt(b -> b[1]));
        int arrows = 0;
        long arrow = Long.MIN_VALUE;
        for (int[] balloon : sorted) {
            if (balloon[0] > arrow) {
                arrows++;
                arrow = balloon[1];
            }
        }
        return arrows;
    }

    /** The smallest number left after removing exactly k digits, without leading zeros. */
    public static String removeKDigits(String number, int k) {
        if (number == null || k < 0 || k > number.length()) {
            throw new IllegalArgumentException("bad number or k");
        }
        StringBuilder stack = new StringBuilder();
        int remove = k;
        for (int i = 0; i < number.length(); i++) {
            char digit = number.charAt(i);
            if (digit < '0' || digit > '9') {
                throw new IllegalArgumentException("not a digit: " + digit);
            }
            while (remove > 0 && !stack.isEmpty() && stack.charAt(stack.length() - 1) > digit) {
                stack.setLength(stack.length() - 1);
                remove--;
            }
            stack.append(digit);
        }
        stack.setLength(stack.length() - remove);
        int start = 0;
        while (start < stack.length() && stack.charAt(start) == '0') {
            start++;
        }
        return start == stack.length() ? "0" : stack.substring(start);
    }

    /** The value that appears once when every other appears twice. */
    public static int singleNumber(int[] values) {
        if (values == null) {
            throw new IllegalArgumentException("values is null");
        }
        int result = 0;
        for (int value : values) {
            result ^= value;
        }
        return result;
    }

    /** The smallest long above x with the same number of 1 bits. */
    public static long nextSameBitCount(long x) {
        if (x <= 0) {
            throw new IllegalArgumentException("x must be positive");
        }
        long lowest = x & -x;
        long ripple = x + lowest;
        if (ripple <= 0) {
            throw new IllegalArgumentException("no larger positive long with the same bit count");
        }
        long ones = ((x ^ ripple) >>> 2) / lowest;
        return ripple | ones;
    }

    /** The cheapest assignment of n workers to n jobs, n at most 16. */
    public static int minAssignmentCost(int[][] cost) {
        if (cost == null || cost.length > 16) {
            throw new IllegalArgumentException("need a square matrix of at most 16 rows");
        }
        int n = cost.length;
        for (int[] row : cost) {
            if (row == null || row.length != n) {
                throw new IllegalArgumentException("the matrix is not square");
            }
        }
        int[] dp = new int[1 << n];
        Arrays.fill(dp, Integer.MAX_VALUE);
        dp[0] = 0;
        for (int mask = 0; mask < (1 << n); mask++) {
            int worker = Integer.bitCount(mask);
            if (dp[mask] == Integer.MAX_VALUE || worker == n) {
                continue;
            }
            for (int job = 0; job < n; job++) {
                if ((mask & (1 << job)) == 0) {
                    int next = mask | (1 << job);
                    dp[next] = Math.min(dp[next], dp[mask] + cost[worker][job]);
                }
            }
        }
        return dp[(1 << n) - 1];
    }

    private static int[][] copy(int[][] intervals, boolean closed) {
        if (intervals == null) {
            throw new IllegalArgumentException("intervals is null");
        }
        int[][] copy = new int[intervals.length][];
        for (int i = 0; i < intervals.length; i++) {
            int[] interval = intervals[i];
            if (interval == null || interval.length != 2
                    || (closed ? interval[0] > interval[1] : interval[0] >= interval[1])) {
                throw new IllegalArgumentException("bad interval at " + i);
            }
            copy[i] = interval.clone();
        }
        return copy;
    }
}
