package dojo;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;

public final class CanaryJudge {
    private CanaryJudge() {
    }

    /** The 99th percentile by nearest rank: the smallest value with at least 99 % of the values at or below it. */
    public static long p99(long[] latenciesMs) {
        if (latenciesMs.length == 0) {
            return 0;
        }
        long[] sorted = latenciesMs.clone();
        Arrays.sort(sorted);
        int rank = (int) Math.ceil(0.99 * sorted.length);
        return sorted[rank - 1];
    }

    public static Verdict judge(Window baseline, Window canary, Thresholds thresholds) {
        check(baseline, "baseline");
        check(canary, "canary");
        if (baseline.requests() < thresholds.minRequests() || canary.requests() < thresholds.minRequests()) {
            return new Verdict(Decision.HOLD, List.of("not enough traffic"));
        }
        List<String> reasons = new ArrayList<>();
        double baselineErrors = rate(baseline);
        double canaryErrors = rate(canary);
        if (canaryErrors - baselineErrors > thresholds.maxErrorRateIncrease()) {
            reasons.add(String.format(Locale.ROOT, "error rate %.2f%% vs %.2f%%", canaryErrors * 100, baselineErrors * 100));
        }
        long baselineP99 = p99(baseline.latenciesMs());
        long canaryP99 = p99(canary.latenciesMs());
        if (canaryP99 > baselineP99 * (1 + thresholds.maxLatencyIncrease())) {
            reasons.add("p99 latency " + canaryP99 + " ms vs " + baselineP99 + " ms");
        }
        return reasons.isEmpty() ? new Verdict(Decision.PROMOTE, List.of()) : new Verdict(Decision.ROLLBACK, List.copyOf(reasons));
    }

    private static double rate(Window window) {
        return (double) window.errors() / window.requests();
    }

    private static void check(Window window, String side) {
        if (window.requests() < 0 || window.errors() < 0 || window.errors() > window.requests()) {
            throw new IllegalArgumentException(side + ": errors must be between 0 and requests");
        }
    }
}
