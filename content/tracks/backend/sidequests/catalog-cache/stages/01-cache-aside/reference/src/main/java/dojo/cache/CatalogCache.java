package dojo.cache;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.Optional;

/** A cache-aside cache in front of the product store. See README.md. */
public final class CatalogCache {

    public static final Duration TTL = Duration.ofSeconds(60);
    public static final Duration NEGATIVE_TTL = Duration.ofSeconds(10);

    private record Entry(Optional<Product> value, Instant expiresAt) {}

    private final ProductStore store;
    private final Clock clock;
    private final int capacity;
    private final LinkedHashMap<String, Entry> entries = new LinkedHashMap<>(16, 0.75f, true);
    private long hits;
    private long misses;

    public CatalogCache(ProductStore store, Clock clock, int capacity) {
        if (capacity < 1) {
            throw new IllegalArgumentException("capacity must be at least 1");
        }
        this.store = store;
        this.clock = clock;
        this.capacity = capacity;
    }

    public Optional<Product> get(String id) {
        Entry entry = entries.get(id);
        if (entry != null && clock.instant().isBefore(entry.expiresAt())) {
            hits++;
            return entry.value();
        }
        misses++;
        Optional<Product> loaded = store.load(id);
        Duration ttl = loaded.isPresent() ? TTL : NEGATIVE_TTL;
        entries.put(id, new Entry(loaded, clock.instant().plus(ttl)));
        Iterator<String> eldest = entries.keySet().iterator();
        while (entries.size() > capacity) {
            eldest.next();
            eldest.remove();
        }
        return loaded;
    }

    public Stats stats() {
        return new Stats(hits, misses, entries.size());
    }
}
