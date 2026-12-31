package dojo;

import java.util.List;
import java.util.Map;
import java.util.Set;

/** Answers questions about what grows where. */
public final class Garden {
    private Garden() {}

    /** Each plant to its beds, both in order; unmodifiable. */
    public static Map<String, Set<Integer>> bedsByPlant(List<Planting> plantings) {
        throw new UnsupportedOperationException("todo beds of " + plantings.size() + " plantings");
    }

    /** The beds with two or more different plants, in ascending order. */
    public static List<Integer> sharedBeds(List<Planting> plantings) {
        throw new UnsupportedOperationException("todo shared beds of " + plantings.size() + " plantings");
    }

    /** The n plants in the most beds, most first, then by name. */
    public static List<String> mostSpread(List<Planting> plantings, int n) {
        throw new UnsupportedOperationException("todo top " + n + " of " + plantings.size() + " plantings");
    }
}
