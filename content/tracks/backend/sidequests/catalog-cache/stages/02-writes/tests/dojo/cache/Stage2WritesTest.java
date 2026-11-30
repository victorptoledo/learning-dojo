package dojo.cache;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.cache.Fakes.FakeStore;
import dojo.cache.Fakes.TestClock;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;

class Stage2WritesTest {

    private final TestClock clock = new TestClock();
    private final FakeStore store = new FakeStore().with("p1", "Kettle", 3_990).with("p2", "Teapot", 2_450);
    private final CatalogCache cache = new CatalogCache(store, clock, 100);
    private final ExecutorService threads = Executors.newCachedThreadPool();

    @AfterEach
    void stopThreads() {
        threads.shutdownNow();
    }

    private static Product kettleAt(long priceCents) {
        return new Product("p1", "Kettle", priceCents);
    }

    @Test
    void anUpdateWritesTheStoreThenDropsTheEntry() {
        cache.get("p1");
        cache.update(kettleAt(3_490));
        assertEquals(List.of("p1"), store.saves);
        assertEquals(Optional.of(kettleAt(3_490)), cache.get("p1"));
        assertEquals(2, store.loadsOf("p1"));
    }

    @Test
    void anUpdateOfAProductThatWasMissingEndsItsNegativeEntry() {
        assertEquals(Optional.empty(), cache.get("p9"));
        cache.update(new Product("p9", "Spoon", 300));
        assertEquals("Spoon", cache.get("p9").orElseThrow().name());
    }

    @Test
    void invalidateDropsOneEntryAndLeavesTheOthers() {
        cache.get("p1");
        cache.get("p2");
        store.data.put("p1", kettleAt(2_990)); // changed by another service
        cache.invalidate("p1");
        assertEquals(Optional.of(kettleAt(2_990)), cache.get("p1"));
        cache.get("p2");
        assertEquals(List.of("p1", "p2", "p1"), store.loads);
        cache.invalidate("never-cached");
    }

    @Test
    void invalidateAllEmptiesTheCache() {
        cache.get("p1");
        cache.get("p2");
        cache.invalidateAll();
        assertEquals(0, cache.stats().size());
        cache.get("p1");
        cache.get("p2");
        assertEquals(4, store.loads.size());
    }

    @Test
    void aLoadThatStartedBeforeAnUpdateDoesNotCacheTheOldValue() throws Exception {
        store.hold();
        Future<Optional<Product>> reader = threads.submit(() -> cache.get("p1"));
        store.awaitEntered(); // the reader has read the old price and is on its way back

        cache.update(kettleAt(3_490));
        store.release();
        assertEquals(Optional.of(kettleAt(3_990)), reader.get(5, TimeUnit.SECONDS));

        assertEquals(Optional.of(kettleAt(3_490)), cache.get("p1"), "the old price was cached after the update");
        assertEquals(2, store.loadsOf("p1"));
    }

    @Test
    void aLoadThatStartedBeforeInvalidateAllDoesNotCacheEither() throws Exception {
        store.hold();
        Future<Optional<Product>> reader = threads.submit(() -> cache.get("p1"));
        store.awaitEntered();
        store.data.put("p1", kettleAt(1_990));
        cache.invalidateAll();
        store.release();
        reader.get(5, TimeUnit.SECONDS);
        assertEquals(Optional.of(kettleAt(1_990)), cache.get("p1"));
    }

    @Test
    void theCacheIsNotLockedWhileTheStoreIsSlow() throws Exception {
        cache.get("p2");
        store.hold();
        Future<Optional<Product>> reader = threads.submit(() -> cache.get("p1"));
        store.awaitEntered();
        Future<Optional<Product>> other = threads.submit(() -> cache.get("p2"));
        assertEquals("Teapot", other.get(2, TimeUnit.SECONDS).orElseThrow().name(),
                "a hit on another key waited for a slow load");
        cache.stats();
        store.release();
        reader.get(5, TimeUnit.SECONDS);
    }

    @Test
    void manyThreadsKeepTheCountersRight() throws Exception {
        cache.get("p1");
        List<Future<?>> all = new java.util.ArrayList<>();
        for (int t = 0; t < 8; t++) {
            all.add(threads.submit(() -> {
                for (int i = 0; i < 5_000; i++) {
                    cache.get("p1");
                }
            }));
        }
        for (Future<?> f : all) {
            f.get(20, TimeUnit.SECONDS);
        }
        assertEquals(new Stats(40_000, 1, 1), cache.stats());
    }
}
