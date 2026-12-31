package dojo;

import java.time.Duration;

/** Finds out how many requests can run at the same time. */
public class ElasticLimit {
    private final int min;
    private final int max;
    private final Duration target;
    private int limit;
    private int running;
    private int goodInARow;

    public ElasticLimit(int start, int min, int max, Duration target) {
        this.limit = start;
        this.min = min;
        this.max = max;
        this.target = target;
    }

    public synchronized boolean tryAcquire() {
        if (running >= limit) {
            return false;
        }
        running++;
        return true;
    }

    public synchronized void release(Duration took, boolean ok) {
        if (running == 0) {
            throw new IllegalStateException("nothing is running");
        }
        boolean busy = 2 * running >= limit;
        running--;
        if (!ok || took.compareTo(target) > 0) {
            // Whole numbers: 10 * 0.7 would be 7.0 only by luck.
            change(limit * 7 / 10);
        } else if (busy && ++goodInARow >= limit) {
            change(limit + 1);
        }
    }

    private void change(int wanted) {
        limit = Math.clamp(wanted, min, max);
        goodInARow = 0;
    }

    public synchronized int limit() {
        return limit;
    }

    public synchronized int running() {
        return running;
    }
}
