package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import java.util.stream.LongStream;
import org.junit.jupiter.api.Test;

class CanaryJudgeGradingTest {
    static final Thresholds T = new Thresholds(500, 0.01, 0.2);

    static long[] oneTo(int n) {
        return LongStream.rangeClosed(1, n).toArray();
    }

    @Test
    void p99_is_the_nearest_rank() {
        assertEquals(99, CanaryJudge.p99(oneTo(100)));
        assertEquals(198, CanaryJudge.p99(oneTo(200)));
        assertEquals(100, CanaryJudge.p99(oneTo(101)));
        assertEquals(7, CanaryJudge.p99(new long[] {7}));
        assertEquals(10, CanaryJudge.p99(new long[] {10, 1, 5}));
        assertEquals(0, CanaryJudge.p99(new long[0]));
    }

    @Test
    void p99_does_not_reorder_the_callers_array() {
        long[] latencies = {30, 10, 20};
        CanaryJudge.p99(latencies);
        assertArrayEquals(new long[] {30, 10, 20}, latencies);
    }

    @Test
    void too_little_traffic_on_either_side_means_hold() {
        Window plenty = new Window(1_000, 0, oneTo(100));
        Window little = new Window(499, 400, oneTo(100));
        assertEquals(new Verdict(Decision.HOLD, List.of("not enough traffic")), CanaryJudge.judge(plenty, little, T));
        assertEquals(Decision.HOLD, CanaryJudge.judge(little, plenty, T).decision());
        assertEquals(Decision.PROMOTE, CanaryJudge.judge(new Window(500, 0, oneTo(100)), new Window(500, 0, oneTo(100)), T).decision());
    }

    @Test
    void the_error_rate_is_compared_with_the_baseline_not_with_zero() {
        Window baseline = new Window(1_000, 50, oneTo(100));
        assertEquals(Decision.PROMOTE, CanaryJudge.judge(baseline, new Window(1_000, 60, oneTo(100)), T).decision());
        Verdict worse = CanaryJudge.judge(baseline, new Window(1_000, 61, oneTo(100)), T);
        assertEquals(Decision.ROLLBACK, worse.decision());
        assertEquals(List.of("error rate 6.10% vs 5.00%"), worse.reasons());
    }

    @Test
    void the_p99_may_grow_only_by_the_allowed_fraction() {
        Window baseline = new Window(1_000, 0, LongStream.rangeClosed(1, 100).map(i -> i * 3).toArray()); // p99 297
        Window same = new Window(1_000, 0, LongStream.rangeClosed(1, 100).map(i -> i >= 99 ? 356 : i * 3).toArray());
        assertEquals(Decision.PROMOTE, CanaryJudge.judge(baseline, same, T).decision());
        Window slow = new Window(1_000, 0, LongStream.rangeClosed(1, 100).map(i -> i >= 99 ? 357 : i * 3).toArray());
        assertEquals(new Verdict(Decision.ROLLBACK, List.of("p99 latency 357 ms vs 297 ms")), CanaryJudge.judge(baseline, slow, T));
    }

    @Test
    void every_reason_is_reported() {
        Window baseline = new Window(1_000, 0, oneTo(100));
        Window bad = new Window(1_000, 100, LongStream.rangeClosed(1, 100).map(i -> i * 10).toArray());
        Verdict verdict = CanaryJudge.judge(baseline, bad, T);
        assertEquals(Decision.ROLLBACK, verdict.decision());
        assertEquals(2, verdict.reasons().size());
        assertTrue(verdict.reasons().get(0).startsWith("error rate"));
        assertTrue(verdict.reasons().get(1).startsWith("p99 latency"));
    }

    @Test
    void impossible_counts_are_rejected() {
        Window fine = new Window(1_000, 0, oneTo(10));
        assertThrows(IllegalArgumentException.class, () -> CanaryJudge.judge(fine, new Window(10, 11, oneTo(10)), T));
        assertThrows(IllegalArgumentException.class, () -> CanaryJudge.judge(new Window(10, -1, oneTo(10)), fine, T));
    }
}
