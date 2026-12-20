package dojo;

import java.util.List;

/** Fixed and sliding windows for Java 21, which has no Gatherers. */
public final class Windows {
    private Windows() {}

    /** Consecutive windows of {@code size} items; the last one may be shorter. */
    public static <T> List<List<T>> fixed(List<T> items, int size) {
        throw new UnsupportedOperationException("todo fixed windows of " + size + " over " + items.size() + " items");
    }

    /** Every run of {@code size} consecutive items; one window with everything when the list is shorter. */
    public static <T> List<List<T>> sliding(List<T> items, int size) {
        throw new UnsupportedOperationException("todo sliding windows of " + size + " over " + items.size() + " items");
    }

    /** The average of each full sliding window. */
    public static List<Double> movingAverage(List<Integer> values, int size) {
        throw new UnsupportedOperationException("todo moving average of " + size + " over " + values.size() + " values");
    }
}
