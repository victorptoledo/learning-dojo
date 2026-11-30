package dojo.overload;

import java.time.Clock;
import java.time.Duration;

/** Retries allowed as a share of recent traffic, so they cannot multiply an outage. See README.md. */
public final class RetryBudget {

    public static final Duration WINDOW = Duration.ofSeconds(10);
    public static final int PERCENT = 10;
    public static final int MIN_RETRIES = 3;

    private final Clock clock;

    public RetryBudget(Clock clock) {
        this.clock = clock;
    }

    public void request() {
        throw new UnsupportedOperationException("todo: write request");
    }

    public boolean tryRetry() {
        throw new UnsupportedOperationException("todo: write tryRetry");
    }

    public boolean tryRetry(Deadline deadline, Duration callTimeout) {
        throw new UnsupportedOperationException("todo: write tryRetry");
    }
}
