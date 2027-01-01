package dojo;

import java.util.List;

/** Napkin math with the latency numbers every programmer should know. See README.md. */
public final class Latency {
    private Latency() {}

    /** The total cost of a plan, in nanoseconds. */
    public static double costNs(List<Step> plan) {
        throw new UnsupportedOperationException("todo: add up count * latency for each step");
    }

    /** A duration with three significant digits in ns, µs, ms or s. */
    public static String human(double ns) {
        throw new UnsupportedOperationException("todo: round, then pick the unit");
    }

    /** The operation that costs the most, and its share of the total. */
    public static Bottleneck bottleneck(List<Step> plan) {
        throw new UnsupportedOperationException("todo: find the dominant step");
    }
}
