package dojo.cache;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.HashMap;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/** A cache-aside cache in front of the product store. See README.md. */
public final class CatalogCache {

    public static final Duration TTL = Duration.ofSeconds(60);
    public static final Duration NEGATIVE_TTL = Duration.ofSeconds(10);

    private record Entry(Optional<Product> value, Instant expiresAt) {}

    private record Stamp(long epoch, long version) {}

    private final ProductStore store;
    private final Clock clock;
    private final int capacity;
    private final LinkedHashMap<String, Entry> entries = new LinkedHashMap<>(16, 0.75f, true);
    private final Map<String, Long> versions = new HashMap<>();
    private long epoch;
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
        Stamp stamp;
        synchronized (this) {
            Entry entry = entries.get(id);
            if (entry != null && clock.instant().isBefore(entry.expiresAt())) {
                hits++;
                return entry.value();
            }
            misses++;
            stamp = stamp(id);
        }
        Optional<Product> loaded = store.load(id); // never while holding the lock
        synchronized (this) {
            keep(id, stamp, loaded);
        }
        return loaded;
    }

    public void update(Product product) {
        store.save(product);
        invalidate(product.id());
    }

    public synchronized void invalidate(String id) {
        entries.remove(id);
        versions.merge(id, 1L, Long::sum);
    }

    public synchronized void invalidateAll() {
        entries.clear();
        epoch++;
    }

    public synchronized Stats stats() {
        return new Stats(hits, misses, entries.size());
    }

    private Stamp stamp(String id) {
        return new Stamp(epoch, versions.getOrDefault(id, 0L));
    }

    /** Caches a loaded value, unless the key was invalidated while it was being loaded. */
    private void keep(String id, Stamp stamp, Optional<Product> value) {
        if (!stamp.equals(stamp(id))) {
            return;
        }
        Duration ttl = value.isPresent() ? TTL : NEGATIVE_TTL;
        entries.put(id, new Entry(value, clock.instant().plus(ttl)));
        Iterator<String> eldest = entries.keySet().iterator();
        while (entries.size() > capacity) {
            eldest.next();
            eldest.remove();
        }
    }
}
