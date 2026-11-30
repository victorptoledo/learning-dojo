package dojo.cache;

import java.time.Clock;
import java.time.Duration;
import java.util.Optional;

/** A cache-aside cache in front of the product store. See README.md. */
public final class CatalogCache {

    public static final Duration TTL = Duration.ofSeconds(60);
    public static final Duration NEGATIVE_TTL = Duration.ofSeconds(10);

    private final ProductStore store;
    private final Clock clock;
    private final int capacity;

    public CatalogCache(ProductStore store, Clock clock, int capacity) {
        this.store = store;
        this.clock = clock;
        this.capacity = capacity;
    }

    public Optional<Product> get(String id) {
        throw new UnsupportedOperationException("todo: write get");
    }

    public Stats stats() {
        throw new UnsupportedOperationException("todo: write stats");
    }
}
