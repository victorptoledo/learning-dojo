package dojo;

import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** A cache that saves later. */
public class WriteBehind {
    private final Store store;
    private final int batch;
    private final Map<String, String> clean = new HashMap<>();
    /** Changing a value keeps the place of the key. */
    private final Map<String, String> dirty = new LinkedHashMap<>();

    public WriteBehind(Store store, int batch) {
        this.store = store;
        this.batch = batch;
    }

    public void put(String key, String value) {
        if (value.equals(clean.get(key))) {
            return;
        }
        clean.remove(key);
        dirty.put(key, value);
        if (dirty.size() >= batch) {
            flush();
        }
    }

    public Optional<String> get(String key) {
        if (dirty.containsKey(key)) {
            return Optional.of(dirty.get(key));
        }
        if (!clean.containsKey(key)) {
            store.load(key).ifPresent(value -> clean.put(key, value));
        }
        return Optional.ofNullable(clean.get(key));
    }

    /** Writes everything that waits and returns how many keys. */
    public int flush() {
        if (dirty.isEmpty()) {
            return 0;
        }
        store.saveAll(Collections.unmodifiableMap(new LinkedHashMap<>(dirty)));
        int written = dirty.size();
        clean.putAll(dirty);
        dirty.clear();
        return written;
    }

    public int dirty() {
        return dirty.size();
    }
}
