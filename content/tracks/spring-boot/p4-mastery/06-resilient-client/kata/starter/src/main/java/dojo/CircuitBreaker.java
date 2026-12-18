package dojo;

import java.time.Clock;
import java.time.Duration;
import java.util.function.Function;
import java.util.function.Supplier;

public final class CircuitBreaker {
    private final String name;

    public CircuitBreaker(String name, int failureThreshold, Duration openFor, Clock clock) {
        this.name = name;
    }

    public BreakerState state() {
        return BreakerState.CLOSED;
    }

    public <T> T call(Supplier<T> call, Function<Throwable, T> fallback) {
        try {
            return call.get();
        } catch (RuntimeException e) {
            return fallback.apply(e);
        }
    }
}
