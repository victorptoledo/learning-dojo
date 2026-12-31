package dojo;

import java.util.Iterator;
import java.util.List;
import java.util.Optional;

/** Merges sorted runs, the newest one first. */
public class Compaction {
    public static Iterator<Entry> merge(List<? extends Iterator<Entry>> runs, boolean lastLevel) {
        throw new UnsupportedOperationException("todo merge");
    }

    public static Optional<String> get(List<List<Entry>> runs, String key) {
        throw new UnsupportedOperationException("todo get");
    }
}
