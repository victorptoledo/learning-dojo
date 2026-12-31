package dojo;

import java.time.Duration;
import java.util.Optional;

/** Decides whether to try again. */
@FunctionalInterface
public interface RetryPolicy {
    /** How long to wait after this many failures, or empty to give up. */
    Optional<Duration> delayAfter(int failures);

    static RetryPolicy never() {
        throw new UnsupportedOperationException("todo never");
    }

    static RetryPolicy fixed(int retries, Duration delay) {
        throw new UnsupportedOperationException("todo fixed " + retries + " " + delay);
    }

    static RetryPolicy doubling(int retries, Duration first) {
        throw new UnsupportedOperationException("todo doubling " + retries + " " + first);
    }
}
