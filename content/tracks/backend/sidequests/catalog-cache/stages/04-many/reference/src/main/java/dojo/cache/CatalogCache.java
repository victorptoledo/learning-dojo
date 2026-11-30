package dojo.cache;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import java.util.concurrent.Executor;

/** A cache-aside cache in front of the product store. See README.md. */
public final class CatalogCache {

    public static final Duration TTL = Duration.ofSeconds(60);
    public static final Duration NEGATIVE_TTL = Duration.ofSeconds(10);
    public static final Duration STALE_GRACE = Duration.ofSeconds(30);

    private record Entry(Optional<Product> value, Instant expiresAt) {}

    private record Stamp(long epoch, long version) {}

    private static final class Flight {
        final CompletableFuture<Optional<Product>> future = new CompletableFuture<>();
        final Stamp stamp;

        Flight(Stamp stamp) {
            this.stamp = stamp;
        }
    }

    private final ProductStore store;
    private final Clock clock;
    private final int capacity;
    private final Executor refresher;
    private final LinkedHashMap<String, Entry> entries = new LinkedHashMap<>(16, 0.75f, true);
    private final Map<String, Long> versions = new HashMap<>();
    private final Map<String, Flight> flights = new HashMap<>();
    private final Set<String> refreshing = new HashSet<>();
    private long epoch;
    private long hits;
    private long misses;

    public CatalogCache(ProductStore store, Clock clock, int capacity) {
        this(store, clock, capacity, null);
    }

    public CatalogCache(ProductStore store, Clock clock, int capacity, Executor refresher) {
        if (capacity < 1) {
            throw new IllegalArgumentException("capacity must be at least 1");
        }
        this.store = store;
        this.clock = clock;
        this.capacity = capacity;
        this.refresher = refresher;
    }

    public Optional<Product> get(String id) {
        Flight flight;
        boolean leader = false;
        Stamp refreshStamp = null;
        synchronized (this) {
            Instant now = clock.instant();
            Entry entry = entries.get(id);
            if (entry != null && now.isBefore(entry.expiresAt())) {
                hits++;
                return entry.value();
            }
            if (entry != null && refresher != null && entry.value().isPresent()
                    && now.isBefore(entry.expiresAt().plus(STALE_GRACE))) {
                hits++;
                if (refreshing.add(id)) {
                    refreshStamp = stamp(id);
                } else {
                    return entry.value();
                }
            }
            if (refreshStamp == null) {
                misses++;
                flight = flights.get(id);
                if (flight == null) {
                    flight = new Flight(stamp(id));
                    flights.put(id, flight);
                    leader = true;
                }
            } else {
                Stamp stamp = refreshStamp;
                Optional<Product> stale = entry.value();
                refresher.execute(() -> refresh(id, stamp));
                return stale;
            }
        }
        if (leader) {
            try {
                Optional<Product> loaded = store.load(id);
                synchronized (this) {
                    flights.remove(id, flight);
                    keep(id, flight.stamp, loaded);
                }
                flight.future.complete(loaded);
            } catch (RuntimeException e) {
                synchronized (this) {
                    flights.remove(id, flight);
                }
                flight.future.completeExceptionally(e);
                throw e;
            }
        }
        try {
            return flight.future.join();
        } catch (CompletionException e) {
            if (e.getCause() instanceof RuntimeException cause) {
                throw cause;
            }
            throw e;
        }
    }

    public Map<String, Optional<Product>> getMany(List<String> ids) {
        Map<String, Optional<Product>> result = new LinkedHashMap<>();
        Map<String, Stamp> missing = new LinkedHashMap<>();
        synchronized (this) {
            Instant now = clock.instant();
            for (String id : ids) {
                if (result.containsKey(id)) {
                    continue;
                }
                Entry entry = entries.get(id);
                if (entry != null && now.isBefore(entry.expiresAt())) {
                    hits++;
                    result.put(id, entry.value());
                } else {
                    misses++;
                    missing.put(id, stamp(id));
                    result.put(id, Optional.empty());
                }
            }
        }
        if (missing.isEmpty()) {
            return result;
        }
        List<String> toLoad = new ArrayList<>(missing.keySet());
        Map<String, Product> loaded = new HashMap<>();
        if (store instanceof BulkProductStore bulk) {
            loaded.putAll(bulk.loadAll(List.copyOf(toLoad)));
        } else {
            for (String id : toLoad) {
                store.load(id).ifPresent(product -> loaded.put(id, product));
            }
        }
        synchronized (this) {
            for (String id : toLoad) {
                Optional<Product> value = Optional.ofNullable(loaded.get(id));
                keep(id, missing.get(id), value);
                result.put(id, value);
            }
        }
        return result;
    }

    public void update(Product product) {
        store.save(product);
        invalidate(product.id());
    }

    public synchronized void invalidate(String id) {
        entries.remove(id);
        versions.merge(id, 1L, Long::sum);
        flights.remove(id);
    }

    public synchronized void invalidateAll() {
        entries.clear();
        epoch++;
        flights.clear();
    }

    public synchronized Stats stats() {
        return new Stats(hits, misses, entries.size());
    }

    private void refresh(String id, Stamp stamp) {
        try {
            Optional<Product> loaded = store.load(id);
            synchronized (this) {
                keep(id, stamp, loaded);
            }
        } catch (RuntimeException e) {
            // keep serving the stale value until its grace ends
        } finally {
            synchronized (this) {
                refreshing.remove(id);
            }
        }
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
