package dojo;

import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.SortedMap;

/** A sorted file with a small index in memory. */
public class SortedFile {
    public static SortedFile write(Disk disk, SortedMap<String, String> data, int perBlock) {
        throw new UnsupportedOperationException("todo write");
    }

    public Optional<String> get(String key) {
        throw new UnsupportedOperationException("todo get");
    }

    public List<Map.Entry<String, String>> range(String from, String to) {
        throw new UnsupportedOperationException("todo range");
    }

    public int indexSize() {
        throw new UnsupportedOperationException("todo indexSize");
    }
}
