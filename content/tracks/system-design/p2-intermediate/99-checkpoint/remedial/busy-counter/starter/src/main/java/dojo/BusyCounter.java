package dojo;

import java.time.Clock;
import java.time.Duration;

/** Counts with many rows, and reads with a small delay. */
public class BusyCounter {
    public BusyCounter(Rows rows, int shards, Duration age, Clock clock) {
        // todo
    }

    public void add(String video, String user, int amount) {
        throw new UnsupportedOperationException("todo add");
    }

    /** The number for everybody. It can be a little old. */
    public long about(String video) {
        throw new UnsupportedOperationException("todo about");
    }

    /** The number for the owner. */
    public long exact(String video) {
        throw new UnsupportedOperationException("todo exact");
    }

    public static String text(long count) {
        throw new UnsupportedOperationException("todo text");
    }
}
