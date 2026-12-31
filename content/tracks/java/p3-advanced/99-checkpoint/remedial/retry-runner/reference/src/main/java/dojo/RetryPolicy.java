package dojo;

import java.time.Duration;
import java.util.Optional;

/** Decides whether to try again. */
@FunctionalInterface
public interface RetryPolicy {
    /** How long to wait after this many failures, or empty to give up. */
    Optional<Duration> delayAfter(int failures);

    static RetryPolicy never() {
        return failures -> Optional.empty();
    }

    static RetryPolicy fixed(int retries, Duration delay) {
        checkRetries(retries);
        return failures -> failures <= retries ? Optional.of(delay) : Optional.empty();
    }

    static RetryPolicy doubling(int retries, Duration first) {
        checkRetries(retries);
        return failures -> failures <= retries
                ? Optional.of(first.multipliedBy(1L << (failures - 1)))
                : Optional.empty();
    }

    private static void checkRetries(int retries) {
        if (retries < 0) {
            throw new IllegalArgumentException("retries must not be negative: " + retries);
        }
    }
}
