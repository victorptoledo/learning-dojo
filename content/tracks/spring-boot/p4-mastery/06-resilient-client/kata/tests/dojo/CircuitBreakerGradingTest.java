package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertInstanceOf;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.Duration;
import java.time.Instant;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;
import org.junit.jupiter.api.Test;

class CircuitBreakerGradingTest {
    final MutableClock clock = new MutableClock(Instant.parse("2026-12-18T10:00:00Z"));
    final CircuitBreaker breaker = new CircuitBreaker("pricing", 3, Duration.ofSeconds(30), clock);
    final AtomicInteger calls = new AtomicInteger();

    String ok() {
        calls.incrementAndGet();
        return "ok";
    }

    String boom() {
        calls.incrementAndGet();
        throw new IllegalStateException("boom");
    }

    void fail(int times) {
        for (int i = 0; i < times; i++) {
            breaker.call(this::boom, e -> "fallback");
        }
    }

    @Test
    void the_fallback_receives_the_failure_and_the_breaker_opens_at_the_threshold() {
        AtomicReference<Throwable> seen = new AtomicReference<>();
        assertEquals("fallback", breaker.call(this::boom, e -> { seen.set(e); return "fallback"; }));
        assertInstanceOf(IllegalStateException.class, seen.get());
        fail(1);
        assertEquals(BreakerState.CLOSED, breaker.state());
        fail(1);
        assertEquals(BreakerState.OPEN, breaker.state());
    }

    @Test
    void only_consecutive_failures_count() {
        fail(2);
        assertEquals("ok", breaker.call(this::ok, e -> "fallback"));
        fail(2);
        assertEquals(BreakerState.CLOSED, breaker.state());
    }

    @Test
    void an_open_breaker_fails_fast_without_calling() {
        fail(3);
        calls.set(0);
        AtomicReference<Throwable> seen = new AtomicReference<>();
        assertEquals("fallback", breaker.call(this::ok, e -> { seen.set(e); return "fallback"; }));
        assertEquals(0, calls.get());
        assertInstanceOf(CallNotPermittedException.class, seen.get());
        clock.advance(Duration.ofSeconds(29));
        assertEquals(BreakerState.OPEN, breaker.state());
    }

    @Test
    void after_the_wait_a_successful_trial_closes_it() {
        fail(3);
        clock.advance(Duration.ofSeconds(30));
        assertEquals(BreakerState.HALF_OPEN, breaker.state());
        assertEquals("ok", breaker.call(this::ok, e -> "fallback"));
        assertEquals(BreakerState.CLOSED, breaker.state());
        fail(2);
        assertEquals(BreakerState.CLOSED, breaker.state(), "closing resets the failure count");
    }

    @Test
    void a_failed_trial_opens_it_again_for_a_full_wait() {
        fail(3);
        clock.advance(Duration.ofSeconds(30));
        fail(1);
        assertEquals(BreakerState.OPEN, breaker.state());
        clock.advance(Duration.ofSeconds(29));
        assertEquals(BreakerState.OPEN, breaker.state());
        clock.advance(Duration.ofSeconds(1));
        assertEquals(BreakerState.HALF_OPEN, breaker.state());
    }

    @Test
    void nonsense_settings_are_refused() {
        assertThrows(IllegalArgumentException.class, () -> new CircuitBreaker("x", 0, Duration.ofSeconds(1), clock));
        assertThrows(IllegalArgumentException.class, () -> new CircuitBreaker("x", 1, Duration.ZERO, clock));
    }
}
