package dojo;

import java.math.BigDecimal;
import java.math.MathContext;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Napkin math with the latency numbers every programmer should know. See README.md. */
public final class Latency {
    private static final List<String> UNITS = List.of("ns", "µs", "ms", "s");
    private static final BigDecimal THOUSAND = BigDecimal.valueOf(1000);

    private Latency() {}

    /** The total cost of a plan, in nanoseconds. */
    public static double costNs(List<Step> plan) {
        return plan.stream().mapToDouble(step -> step.count() * step.operation().ns()).sum();
    }

    /** A duration with three significant digits in ns, µs, ms or s. */
    public static String human(double ns) {
        if (ns < 0) {
            throw new IllegalArgumentException("a duration cannot be negative");
        }
        BigDecimal value = new BigDecimal(ns).round(new MathContext(3));
        int unit = 0;
        while (value.compareTo(THOUSAND) >= 0 && unit < UNITS.size() - 1) {
            value = value.movePointLeft(3);
            unit++;
        }
        return value.stripTrailingZeros().toPlainString() + " " + UNITS.get(unit);
    }

    /** The operation that costs the most, and its share of the total. */
    public static Bottleneck bottleneck(List<Step> plan) {
        // a LinkedHashMap keeps the order of the plan, so the first of equal operations stays first
        Map<Operation, Double> totals = new LinkedHashMap<>();
        for (Step step : plan) {
            totals.merge(step.operation(), costNs(List.of(step)), Double::sum);
        }
        Operation worst = null;
        for (Operation operation : totals.keySet()) {
            if (worst == null || totals.get(operation) > totals.get(worst)) {
                worst = operation;
            }
        }
        double total = costNs(plan);
        if (total == 0) {
            throw new IllegalArgumentException("the plan costs nothing");
        }
        return new Bottleneck(worst, totals.get(worst) / total);
    }
}
