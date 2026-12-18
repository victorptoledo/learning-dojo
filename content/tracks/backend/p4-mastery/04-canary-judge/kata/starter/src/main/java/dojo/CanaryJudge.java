package dojo;

import java.util.Arrays;
import java.util.List;

public final class CanaryJudge {
    private CanaryJudge() {
    }

    /** The 99th percentile by nearest rank. */
    public static long p99(long[] latenciesMs) {
        Arrays.sort(latenciesMs);
        return latenciesMs[(int) (latenciesMs.length * 0.99)];
    }

    public static Verdict judge(Window baseline, Window canary, Thresholds thresholds) {
        double canaryErrors = (double) canary.errors() / canary.requests();
        if (canaryErrors > thresholds.maxErrorRateIncrease()) {
            return new Verdict(Decision.ROLLBACK, List.of("error rate"));
        }
        return new Verdict(Decision.PROMOTE, List.of());
    }
}
