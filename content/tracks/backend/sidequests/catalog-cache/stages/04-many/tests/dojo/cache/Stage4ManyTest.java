package dojo.cache;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.cache.Fakes.FakeStore;
import dojo.cache.Fakes.TestClock;
import java.time.Duration;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.CopyOnWriteArrayList;
import org.junit.jupiter.api.Test;

class Stage4ManyTest {

    /** A bulk store over the same data as {@link FakeStore}, recording each round trip. */
    private static final class FakeBulkStore implements BulkProductStore {
        final FakeStore single = new FakeStore()
                .with("p1", "Kettle", 3_990)
                .with("p2", "Teapot", 2_450)
                .with("p3", "Mug", 890);
        final List<List<String>> batches = new CopyOnWriteArrayList<>();
        RuntimeException failure;

        @Override
        public Map<String, Product> loadAll(List<String> ids) {
            batches.add(List.copyOf(ids));
            if (failure != null) {
                throw failure;
            }
            Map<String, Product> found = new HashMap<>();
            for (String id : ids) {
                Product product = single.data.get(id);
                if (product != null) {
                    found.put(id, product);
                }
            }
            return found;
        }

        @Override
        public Optional<Product> load(String id) {
            return single.load(id);
        }

        @Override
        public void save(Product product) {
            single.save(product);
        }
    }

    private final TestClock clock = new TestClock();
    private final FakeBulkStore store = new FakeBulkStore();
    private final CatalogCache cache = new CatalogCache(store, clock, 100);

    private static Optional<Product> product(String id, String name, long priceCents) {
        return Optional.of(new Product(id, name, priceCents));
    }

    @Test
    void theMissesOfAPageLoadInOneRoundTrip() {
        Map<String, Optional<Product>> page = cache.getMany(List.of("p2", "p1", "p2", "p9"));
        assertEquals(List.of("p2", "p1", "p9"), new ArrayList<>(page.keySet()), "the order of the first sightings");
        assertEquals(product("p2", "Teapot", 2_450), page.get("p2"));
        assertEquals(product("p1", "Kettle", 3_990), page.get("p1"));
        assertEquals(Optional.empty(), page.get("p9"));
        assertEquals(List.of(List.of("p2", "p1", "p9")), store.batches);
        assertEquals(List.of(), store.single.loads, "no product may be loaded one by one");
        assertEquals(new Stats(0, 3, 3), cache.stats());
    }

    @Test
    void cachedProductsAreNotAskedAgain() {
        cache.get("p1");
        cache.getMany(List.of("p1", "p2", "p3"));
        assertEquals(List.of(List.of("p2", "p3")), store.batches);
        cache.getMany(List.of("p3", "p1", "p2"));
        assertEquals(1, store.batches.size(), "a page of hits must not reach the store");
        assertEquals(new Stats(4, 3, 3), cache.stats());
    }

    @Test
    void whatAPageLoadedServesSingleGetsWithTheSameExpiries() {
        cache.getMany(List.of("p1", "p9"));
        assertEquals(product("p1", "Kettle", 3_990), cache.get("p1"));
        assertEquals(Optional.empty(), cache.get("p9"));
        assertEquals(List.of(), store.single.loads);
        clock.advance(Duration.ofSeconds(10));
        cache.get("p9");
        assertEquals(List.of("p9"), store.single.loads);
    }

    @Test
    void anEmptyPageIsEmpty() {
        assertEquals(Map.of(), cache.getMany(List.of()));
        assertEquals(List.of(), store.batches);
    }

    @Test
    void aFailedRoundTripFailsThePageAndCachesNothing() {
        store.failure = new IllegalStateException("database down");
        assertThrows(IllegalStateException.class, () -> cache.getMany(List.of("p1", "p2")));
        store.failure = null;
        cache.getMany(List.of("p1", "p2"));
        assertEquals(2, store.batches.size());
    }

    @Test
    void anUpdateDuringThePageStillWins() {
        cache.getMany(List.of("p1"));
        cache.update(new Product("p1", "Kettle", 3_490));
        assertEquals(product("p1", "Kettle", 3_490), cache.getMany(List.of("p1")).get("p1"));
    }

    @Test
    void aStoreWithoutBulkLoadsIsAskedOneByOne() {
        FakeStore plain = new FakeStore().with("p1", "Kettle", 3_990).with("p2", "Teapot", 2_450);
        CatalogCache simple = new CatalogCache(plain, clock, 100);
        Map<String, Optional<Product>> page = simple.getMany(List.of("p1", "p2", "p1"));
        assertEquals(List.of("p1", "p2"), new ArrayList<>(page.keySet()));
        assertEquals(List.of("p1", "p2"), plain.loads);
    }
}
