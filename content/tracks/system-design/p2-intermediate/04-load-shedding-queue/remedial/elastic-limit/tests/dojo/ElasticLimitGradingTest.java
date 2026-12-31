package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.concurrent.Executors;
import org.junit.jupiter.api.Test;

class ElasticLimitGradingTest {
    static final Duration FAST = Duration.ofMillis(50);
    static final Duration TARGET = Duration.ofMillis(200);

    static ElasticLimit full(int start, int min, int max) {
        var limit = new ElasticLimit(start, min, max, TARGET);
        while (limit.tryAcquire()) {
        }
        return limit;
    }

    /** One request ends well and another one takes its place. */
    static void good(ElasticLimit limit, int times) {
        for (int i = 0; i < times; i++) {
            limit.release(FAST, true);
            limit.tryAcquire();
        }
    }

    @Test
    void slowly_up() {
        var limit = full(4, 1, 100);
        good(limit, 3);
        assertEquals(4, limit.limit());
        good(limit, 1);
        assertEquals(5, limit.limit());
        assertTrue(limit.tryAcquire());
        good(limit, 4);
        assertEquals(5, limit.limit());
        good(limit, 1);
        assertEquals(6, limit.limit());
    }

    @Test
    void quickly_down() {
        var limit = full(100, 10, 100);
        limit.release(FAST, false);
        assertEquals(70, limit.limit());
        assertEquals(99, limit.running());
        assertFalse(limit.tryAcquire(), "still more than the limit");
        limit.release(TARGET.plusNanos(1), true);
        assertEquals(49, limit.limit());
        limit.release(TARGET, true);
        assertEquals(49, limit.limit(), "exactly the target is good");
        for (int i = 0; i < 10; i++) {
            limit.release(FAST, false);
        }
        assertEquals(10, limit.limit());
    }

    @Test
    void a_bad_one_breaks_the_row() {
        var limit = full(10, 10, 100);
        good(limit, 9);
        limit.release(FAST, false);
        limit.tryAcquire();
        assertEquals(10, limit.limit(), "10 is the minimum");
        good(limit, 9);
        assertEquals(10, limit.limit());
        good(limit, 1);
        assertEquals(11, limit.limit());
    }

    @Test
    void a_quiet_night_proves_nothing() {
        var limit = new ElasticLimit(10, 1, 100, TARGET);
        for (int i = 0; i < 100; i++) {
            limit.tryAcquire();
            limit.release(FAST, true);
        }
        assertEquals(10, limit.limit());
        for (int i = 0; i < 5; i++) {
            limit.tryAcquire();
        }
        good(limit, 10);
        assertEquals(11, limit.limit(), "half of the limit is busy");
    }

    @Test
    void the_borders() {
        var limit = full(5, 1, 5);
        good(limit, 50);
        assertEquals(5, limit.limit());
        var empty = new ElasticLimit(2, 1, 5, TARGET);
        assertThrows(IllegalStateException.class, () -> empty.release(FAST, true));
    }

    @Test
    void many_threads_never_pass_the_limit() {
        var limit = new ElasticLimit(5, 5, 5, TARGET);
        int[] worst = {0};
        try (var threads = Executors.newFixedThreadPool(8)) {
            for (int t = 0; t < 8; t++) {
                threads.submit(() -> {
                    for (int i = 0; i < 20_000; i++) {
                        if (limit.tryAcquire()) {
                            int now = limit.running();
                            synchronized (worst) {
                                worst[0] = Math.max(worst[0], now);
                            }
                            limit.release(FAST, true);
                        }
                    }
                });
            }
        }
        assertTrue(worst[0] >= 1 && worst[0] <= 5, "saw " + worst[0]);
        assertEquals(0, limit.running());
    }
}
