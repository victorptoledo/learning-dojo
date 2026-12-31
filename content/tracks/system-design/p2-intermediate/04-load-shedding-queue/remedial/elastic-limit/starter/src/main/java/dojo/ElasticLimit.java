package dojo;

import java.time.Duration;

/** Finds out how many requests can run at the same time. */
public class ElasticLimit {
    public ElasticLimit(int start, int min, int max, Duration target) {
        // todo
    }

    public boolean tryAcquire() {
        throw new UnsupportedOperationException("todo tryAcquire");
    }

    public void release(Duration took, boolean ok) {
        throw new UnsupportedOperationException("todo release");
    }

    public int limit() {
        throw new UnsupportedOperationException("todo limit");
    }

    public int running() {
        throw new UnsupportedOperationException("todo running");
    }
}
