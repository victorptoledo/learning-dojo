package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.Map;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;

class LimiterGradingTest {
    static class MovingClock extends Clock {
        volatile Instant now = Instant.parse("2030-01-01T12:00:30Z");

        @Override
        public Instant instant() {
            return now;
        }

        @Override
        public ZoneId getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(ZoneId zone) {
            return this;
        }
    }

    final MovingClock clock = new MovingClock();
    final Limiter limiter = new Limiter(3, Duration.ofSeconds(60), clock);

    void pass(long millis) {
        clock.now = clock.now.plusMillis(millis);
    }

    /** "200 2 60" is the status, the remaining requests and the seconds until the reset. */
    void check(String expected) {
        Answer answer = limiter.check("ada");
        assertEquals(expected, answer.status() + " " + answer.headers().get("ratelimit-remaining") + " " + answer.headers().get("ratelimit-reset"));
    }

    @Test
    void the_window_moves_with_the_time() {
        check("200 2 60");
        pass(20_000);
        check("200 1 40");
        check("200 0 40");
        pass(39_999);
        check("429 0 1");
        pass(1);
        check("200 0 20");
        check("429 0 20");
        pass(20_000);
        check("200 1 40");
    }

    @Test
    void waiting_as_told_is_enough() {
        check("200 2 60");
        check("200 1 60");
        check("200 0 60");
        for (int i = 0; i < 59; i++) {
            pass(1_000);
            check("429 0 " + (59 - i));
        }
        pass(1_000);
        check("200 2 60");
    }

    @Test
    void the_headers() {
        limiter.check("ada");
        limiter.check("ada");
        assertEquals(Map.of("ratelimit-limit", "3", "ratelimit-remaining", "0", "ratelimit-reset", "60"), limiter.check("ada").headers());
        pass(100);
        assertEquals(new Answer(429, Map.of("ratelimit-limit", "3", "ratelimit-remaining", "0", "ratelimit-reset", "60", "retry-after", "60")),
                limiter.check("ada"));
    }

    @Test
    void a_limit_of_zero() {
        var closed = new Limiter(0, Duration.ofSeconds(30), clock);
        assertEquals("30", closed.check("ada").headers().get("retry-after"));
        assertEquals(429, closed.check("ada").status());
    }

    @Test
    void clients_do_not_share_and_are_forgotten() {
        for (int i = 0; i < 4; i++) {
            limiter.check("bob");
        }
        check("200 2 60");
        assertEquals(2, limiter.clients());
        pass(30_000);
        limiter.check("eve");
        pass(30_000);
        limiter.cleanUp();
        assertEquals(1, limiter.clients());
        limiter.cleanUp();
        pass(30_000);
        limiter.cleanUp();
        assertEquals(0, limiter.clients());
    }

    @Test
    void many_threads_get_only_the_limit() {
        var large = new Limiter(1_000, Duration.ofSeconds(60), clock);
        AtomicInteger allowed = new AtomicInteger();
        try (var threads = Executors.newFixedThreadPool(8)) {
            for (int t = 0; t < 8; t++) {
                threads.submit(() -> {
                    for (int i = 0; i < 500; i++) {
                        if (large.check("ada").status() == 200) {
                            allowed.incrementAndGet();
                        }
                    }
                });
            }
        }
        assertEquals(1_000, allowed.get());
    }
}
