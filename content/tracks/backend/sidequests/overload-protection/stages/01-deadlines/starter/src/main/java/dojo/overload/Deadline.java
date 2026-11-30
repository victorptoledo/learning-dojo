package dojo.overload;

import java.time.Clock;
import java.time.Duration;

/** How long a request may still take, carried from service to service. See README.md. */
public final class Deadline {

    public static final Duration DEFAULT_BUDGET = Duration.ofSeconds(5);
    public static final Duration MAX_BUDGET = Duration.ofSeconds(30);
    public static final Duration MARGIN = Duration.ofMillis(20);
    public static final Duration MIN_CALL = Duration.ofMillis(10);

    private Deadline() {}

    public static Deadline after(Clock clock, Duration budget) {
        throw new UnsupportedOperationException("todo: write after");
    }

    public static Deadline fromHeader(Clock clock, String value) {
        throw new UnsupportedOperationException("todo: write fromHeader");
    }

    public Duration remaining() {
        throw new UnsupportedOperationException("todo: write remaining");
    }

    public boolean expired() {
        throw new UnsupportedOperationException("todo: write expired");
    }

    public Duration forCall(Duration callTimeout) {
        throw new UnsupportedOperationException("todo: write forCall");
    }

    public String toHeader() {
        throw new UnsupportedOperationException("todo: write toHeader");
    }
}
