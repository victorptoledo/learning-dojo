package dojo;

import java.time.Clock;
import java.time.Duration;

/** The time that all calls of a request share. */
public class Budget {
    public Budget(Duration total, Clock clock) {
        // todo
    }

    public Duration left() {
        throw new UnsupportedOperationException("todo left");
    }

    public Duration timeout(Duration wanted) {
        throw new UnsupportedOperationException("todo timeout");
    }

    public Budget share(Duration most, Duration reserve) {
        throw new UnsupportedOperationException("todo share");
    }
}
