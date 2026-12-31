package dojo;

import java.util.Optional;

/** A cache that saves later. */
public class WriteBehind {
    public WriteBehind(Store store, int batch) {
        // todo
    }

    public void put(String key, String value) {
        throw new UnsupportedOperationException("todo put");
    }

    public Optional<String> get(String key) {
        throw new UnsupportedOperationException("todo get");
    }

    /** Writes everything that waits and returns how many keys. */
    public int flush() {
        throw new UnsupportedOperationException("todo flush");
    }

    public int dirty() {
        throw new UnsupportedOperationException("todo dirty");
    }
}
