package dojo;

import java.time.Clock;
import java.time.Duration;
import java.util.function.Supplier;

/** A fuse in front of a service that can fail. */
public class Breaker {
    public enum State {
        CLOSED,
        OPEN,
        HALF_OPEN
    }

    public Breaker(int calls, double failRate, Duration rest, Clock clock) {
        // todo
    }

    public <T> T call(Supplier<T> action, Supplier<T> fallback) {
        throw new UnsupportedOperationException("todo call");
    }

    public State state() {
        throw new UnsupportedOperationException("todo state");
    }
}
