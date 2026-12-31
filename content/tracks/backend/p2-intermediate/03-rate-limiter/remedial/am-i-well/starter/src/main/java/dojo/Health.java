package dojo;

import java.util.SortedMap;
import java.util.function.BooleanSupplier;

/** Answers whether this service must be restarted or needs a break. */
public class Health {
    public enum Kind {
        LIVE,
        READY,
        INFO
    }

    public Health(int downAfter, int upAfter) {
        // todo
    }

    public void add(String name, Kind kind, BooleanSupplier check) {
        throw new UnsupportedOperationException("todo add");
    }

    public void run() {
        throw new UnsupportedOperationException("todo run");
    }

    public boolean live() {
        throw new UnsupportedOperationException("todo live");
    }

    public boolean ready() {
        throw new UnsupportedOperationException("todo ready");
    }

    public void drain() {
        throw new UnsupportedOperationException("todo drain");
    }

    public SortedMap<String, String> details() {
        throw new UnsupportedOperationException("todo details");
    }
}
