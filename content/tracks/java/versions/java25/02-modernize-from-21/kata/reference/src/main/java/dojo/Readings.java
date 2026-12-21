package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.stream.Gatherers;

/** Sensor readings, moved to Java 25. */
public final class Readings {
    private Readings() {}

    /** The average of each full sliding window of {@code size} values. */
    public static List<Double> movingAverage(List<Integer> values, int size) {
        if (size < 1) {
            throw new IllegalArgumentException("size must be at least 1, was " + size);
        }
        return values.stream()
                .gather(Gatherers.windowSliding(size))
                .filter(window -> window.size() == size)
                .map(window -> window.stream().mapToInt(Integer::intValue).average().orElseThrow())
                .toList();
    }

    /** The texts that are whole numbers, parsed, in order; the others are skipped. */
    public static List<Integer> parseAll(List<String> texts) {
        List<Integer> numbers = new ArrayList<>();
        for (String text : texts) {
            try {
                numbers.add(Integer.parseInt(text.strip()));
            } catch (NumberFormatException _) {
                // not a number: skip it
            }
        }
        return List.copyOf(numbers);
    }
}
