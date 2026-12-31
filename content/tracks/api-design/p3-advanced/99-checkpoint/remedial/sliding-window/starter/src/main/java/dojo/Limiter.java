package dojo;

import java.time.Clock;
import java.time.Duration;

/** Allows so many requests in every window of time. */
public class Limiter {
    public Limiter(int limit, Duration window, Clock clock) {
        // todo
    }

    public Answer check(String client) {
        throw new UnsupportedOperationException("todo check");
    }

    public int clients() {
        throw new UnsupportedOperationException("todo clients");
    }

    /** Forgets clients that have nothing in the window. */
    public void cleanUp() {
        throw new UnsupportedOperationException("todo cleanUp");
    }
}
