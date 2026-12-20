package dojo;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.function.Function;
import java.util.function.Supplier;

/**
 * CLOSED counts consecutive failures; at the threshold it OPENs and fails fast. After openFor,
 * the next call is a HALF_OPEN trial: success closes the breaker, failure opens it again.
 */
public final class CircuitBreaker {
    private final String name;
    private final int failureThreshold;
    private final Duration openFor;
    private final Clock clock;
    private BreakerState state = BreakerState.CLOSED;
    private int failures;
    private Instant openedAt;

    public CircuitBreaker(String name, int failureThreshold, Duration openFor, Clock clock) {
        if (failureThreshold < 1 || openFor.isNegative() || openFor.isZero()) {
            throw new IllegalArgumentException("threshold must be at least 1 and openFor positive");
        }
        this.name = name;
        this.failureThreshold = failureThreshold;
        this.openFor = openFor;
        this.clock = clock;
    }

    public synchronized BreakerState state() {
        if (state == BreakerState.OPEN && !clock.instant().isBefore(openedAt.plus(openFor))) {
            state = BreakerState.HALF_OPEN;
        }
        return state;
    }

    /** Whether a call would be attempted now. */
    public synchronized boolean permits() {
        return state() != BreakerState.OPEN;
    }

    public <T> T call(Supplier<T> call, Function<Throwable, T> fallback) {
        if (!permits()) {
            return fallback.apply(new CallNotPermittedException(name));
        }
        T result;
        try {
            result = call.get();
        } catch (RuntimeException e) {
            onFailure();
            return fallback.apply(e);
        }
        onSuccess();
        return result;
    }

    private synchronized void onSuccess() {
        state = BreakerState.CLOSED;
        failures = 0;
    }

    private synchronized void onFailure() {
        failures++;
        if (state == BreakerState.HALF_OPEN || failures >= failureThreshold) {
            state = BreakerState.OPEN;
            openedAt = clock.instant();
            failures = 0;
        }
    }
}
