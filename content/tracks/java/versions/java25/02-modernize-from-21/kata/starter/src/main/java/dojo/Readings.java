package dojo;

import java.util.ArrayList;
import java.util.List;

/** Sensor readings, written for Java 21. */
public final class Readings {
    private Readings() {}

    /** The average of each full sliding window of {@code size} values. */
    public static List<Double> movingAverage(List<Integer> values, int size) {
        if (size < 1) {
            throw new IllegalArgumentException("size must be at least 1, was " + size);
        }
        // todo Java 25: Gatherers.windowSliding instead of this loop
        List<Double> averages = new ArrayList<>();
        for (int from = 0; from + size <= values.size(); from++) {
            long sum = 0;
            for (int i = from; i < from + size; i++) {
                sum += values.get(i);
            }
            averages.add((double) sum / size);
        }
        return List.copyOf(averages);
    }

    /** The texts that are whole numbers, parsed, in order; the others are skipped. */
    public static List<Integer> parseAll(List<String> texts) {
        List<Integer> numbers = new ArrayList<>();
        for (String text : texts) {
            try {
                numbers.add(Integer.parseInt(text.strip()));
            } catch (NumberFormatException ignored) { // todo Java 25: an unnamed variable
                // not a number: skip it
            }
        }
        return List.copyOf(numbers);
    }
}
