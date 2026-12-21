package dojo;

import java.util.ArrayList;
import java.util.List;

/** Fixed and sliding windows for Java 21, which has no Gatherers. */
public final class Windows {
    private Windows() {}

    /** Consecutive windows of {@code size} items; the last one may be shorter. */
    public static <T> List<List<T>> fixed(List<T> items, int size) {
        requirePositive(size);
        List<List<T>> windows = new ArrayList<>();
        for (int from = 0; from < items.size(); from += size) {
            windows.add(List.copyOf(items.subList(from, Math.min(from + size, items.size()))));
        }
        return List.copyOf(windows);
    }

    /** Every run of {@code size} consecutive items; one window with everything when the list is shorter. */
    public static <T> List<List<T>> sliding(List<T> items, int size) {
        requirePositive(size);
        if (items.isEmpty()) {
            return List.of();
        }
        if (items.size() < size) {
            return List.of(List.copyOf(items));
        }
        List<List<T>> windows = new ArrayList<>();
        for (int from = 0; from + size <= items.size(); from++) {
            windows.add(List.copyOf(items.subList(from, from + size)));
        }
        return List.copyOf(windows);
    }

    /** The average of each full sliding window. */
    public static List<Double> movingAverage(List<Integer> values, int size) {
        requirePositive(size);
        if (values.size() < size) {
            return List.of();
        }
        return sliding(values, size).stream()
                .map(window -> window.stream().mapToInt(Integer::intValue).average().orElseThrow())
                .toList();
    }

    private static void requirePositive(int size) {
        if (size < 1) {
            throw new IllegalArgumentException("size must be at least 1, was " + size);
        }
    }
}
