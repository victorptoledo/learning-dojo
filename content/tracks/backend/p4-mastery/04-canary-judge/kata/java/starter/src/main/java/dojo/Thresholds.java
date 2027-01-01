package dojo;

/**
 * @param minRequests          traffic each side needs before a decision means anything
 * @param maxErrorRateIncrease how much higher the canary's error rate may be, in absolute terms (0.01 = one point)
 * @param maxLatencyIncrease   how much higher the canary's p99 may be, relative to the baseline (0.2 = 20 %)
 */
public record Thresholds(long minRequests, double maxErrorRateIncrease, double maxLatencyIncrease) {
}
