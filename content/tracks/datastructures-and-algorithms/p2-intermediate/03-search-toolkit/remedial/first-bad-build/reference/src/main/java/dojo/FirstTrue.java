package dojo;

import java.util.function.LongPredicate;

/** One binary search for a border between false and true. */
public class FirstTrue {
    /** The first number of low … high - 1 where the test is true, or high. */
    public static long firstTrue(long low, long high, LongPredicate test) {
        while (low < high) {
            long middle = low + (high - low) / 2;
            if (test.test(middle)) {
                high = middle;
            } else {
                low = middle + 1;
            }
        }
        return low;
    }

    /** The biggest r with r * r <= n. */
    public static long squareRoot(long n) {
        return firstTrue(1, Math.max(n, 1) / 2 + 2, r -> r > n / r) - 1;
    }

    /** How often the value is in the sorted array. */
    public static int count(int[] sorted, int value) {
        long first = firstTrue(0, sorted.length, i -> sorted[(int) i] >= value);
        long after = firstTrue(first, sorted.length, i -> sorted[(int) i] > value);
        return (int) (after - first);
    }
}
