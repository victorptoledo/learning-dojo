package dojo;

import java.util.List;

/** The last values that were added, in an array that never grows. */
public class LastFew<T> {
    public LastFew(int capacity) {
        // todo
    }

    public void add(T value) {
        throw new UnsupportedOperationException("todo add");
    }

    /** The value at the index, counted from the oldest. */
    public T get(int index) {
        throw new UnsupportedOperationException("todo get");
    }

    public int size() {
        throw new UnsupportedOperationException("todo size");
    }

    /** From the oldest to the newest. */
    public List<T> toList() {
        throw new UnsupportedOperationException("todo toList");
    }
}
