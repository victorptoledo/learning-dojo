package dojo.cache;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertInstanceOf;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.cache.Fakes.FakeStore;
import dojo.cache.Fakes.TestClock;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.Executor;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.function.BooleanSupplier;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;

class Stage3StampedeTest {

    private final TestClock clock = new TestClock();
    private final FakeStore store = new FakeStore().with("p1", "Kettle", 3_990);
    private final ExecutorService threads = Executors.newCachedThreadPool();

    /** Runs background refreshes only when the test says so. */
    private static final class ManualExecutor implements Executor {
        final List<Runnable> tasks = new ArrayList<>();

        @Override
        public synchronized void execute(Runnable task) {
            tasks.add(task);
        }

        synchronized int pending() {
            return tasks.size();
        }

        void runAll() {
            List<Runnable> now;
            synchronized (this) {
                now = new ArrayList<>(tasks);
                tasks.clear();
            }
            now.forEach(Runnable::run);
        }
    }

    @AfterEach
    void stopThreads() {
        threads.shutdownNow();
    }

    private static void await(BooleanSupplier condition, String what) throws InterruptedException {
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(5);
        while (!condition.getAsBoolean()) {
            if (System.nanoTime() > deadline) {
                throw new AssertionError("timed out waiting: " + what);
            }
            Thread.sleep(1);
        }
    }

    private static Product kettleAt(long priceCents) {
        return new Product("p1", "Kettle", priceCents);
    }

    @Test
    void concurrentMissesShareOneLoad() throws Exception {
        CatalogCache cache = new CatalogCache(store, clock, 100);
        store.hold();
        List<Future<Optional<Product>>> readers = new ArrayList<>();
        for (int i = 0; i < 8; i++) {
            readers.add(threads.submit(() -> cache.get("p1")));
        }
        store.awaitEntered();
        await(() -> cache.stats().misses() == 8, "eight misses");
        store.release();
        for (Future<Optional<Product>> reader : readers) {
            assertEquals(Optional.of(kettleAt(3_990)), reader.get(5, TimeUnit.SECONDS));
        }
        assertEquals(1, store.loadsOf("p1"), "the stampede reached the store");
        cache.get("p1");
        assertEquals(1, store.loadsOf("p1"));
    }

    @Test
    void aFailedSharedLoadFailsEveryWaiterAndIsNotCached() throws Exception {
        CatalogCache cache = new CatalogCache(store, clock, 100);
        store.hold();
        List<Future<Optional<Product>>> readers = new ArrayList<>();
        for (int i = 0; i < 4; i++) {
            readers.add(threads.submit(() -> cache.get("p1")));
        }
        store.awaitEntered();
        await(() -> cache.stats().misses() == 4, "four misses");
        store.failWith(new IllegalStateException("database down"));
        store.release();
        for (Future<Optional<Product>> reader : readers) {
            ExecutionException e = assertThrows(ExecutionException.class, () -> reader.get(5, TimeUnit.SECONDS));
            IllegalStateException cause = assertInstanceOf(IllegalStateException.class, e.getCause());
            assertEquals("database down", cause.getMessage());
        }
        store.failWith(null);
        assertEquals(Optional.of(kettleAt(3_990)), cache.get("p1"));
        assertEquals(2, store.loadsOf("p1"));
    }

    @Test
    void aReaderAfterAnUpdateDoesNotJoinTheOldLoad() throws Exception {
        CatalogCache cache = new CatalogCache(store, clock, 100);
        store.hold();
        Future<Optional<Product>> before = threads.submit(() -> cache.get("p1"));
        store.awaitEntered();
        cache.update(kettleAt(3_490));
        Future<Optional<Product>> after = threads.submit(() -> cache.get("p1"));
        await(() -> store.loadsOf("p1") == 2, "a second load after the update");
        store.release();
        assertEquals(Optional.of(kettleAt(3_990)), before.get(5, TimeUnit.SECONDS));
        assertEquals(Optional.of(kettleAt(3_490)), after.get(5, TimeUnit.SECONDS));
        assertEquals(Optional.of(kettleAt(3_490)), cache.get("p1"));
        assertEquals(2, store.loadsOf("p1"));
    }

    @Test
    void anExpiredEntryIsServedWhileOneRefreshRunsInTheBackground() {
        ManualExecutor refresher = new ManualExecutor();
        CatalogCache cache = new CatalogCache(store, clock, 100, refresher);
        cache.get("p1");
        clock.advance(Duration.ofSeconds(60));
        store.data.put("p1", kettleAt(3_490));

        assertEquals(Optional.of(kettleAt(3_990)), cache.get("p1"));
        assertEquals(Optional.of(kettleAt(3_990)), cache.get("p1"));
        assertEquals(1, refresher.pending(), "one refresh per key at a time");
        assertEquals(1, store.loadsOf("p1"), "the refresh ran in the caller's thread");

        refresher.runAll();
        assertEquals(2, store.loadsOf("p1"));
        assertEquals(Optional.of(kettleAt(3_490)), cache.get("p1"));
        assertEquals(0, refresher.pending());
        assertEquals(new Stats(3, 1, 1), cache.stats());
    }

    @Test
    void pastTheGraceAnExpiredEntryIsAPlainMiss() {
        ManualExecutor refresher = new ManualExecutor();
        CatalogCache cache = new CatalogCache(store, clock, 100, refresher);
        cache.get("p1");
        clock.advance(Duration.ofSeconds(90));
        store.data.put("p1", kettleAt(3_490));
        assertEquals(Optional.of(kettleAt(3_490)), cache.get("p1"));
        assertEquals(0, refresher.pending());
    }

    @Test
    void aFailedRefreshKeepsTheStaleValueAndTriesAgainLater() {
        ManualExecutor refresher = new ManualExecutor();
        CatalogCache cache = new CatalogCache(store, clock, 100, refresher);
        cache.get("p1");
        clock.advance(Duration.ofSeconds(61));
        cache.get("p1");
        store.failWith(new IllegalStateException("database down"));
        refresher.runAll();
        assertEquals(Optional.of(kettleAt(3_990)), cache.get("p1"));
        assertEquals(1, refresher.pending(), "the next request should schedule another refresh");
    }

    @Test
    void missingProductsAreNeverServedStale() {
        ManualExecutor refresher = new ManualExecutor();
        CatalogCache cache = new CatalogCache(store, clock, 100, refresher);
        cache.get("p9");
        clock.advance(Duration.ofSeconds(11));
        store.data.put("p9", new Product("p9", "Spoon", 300));
        assertEquals("Spoon", cache.get("p9").orElseThrow().name());
        assertEquals(0, refresher.pending());
    }
}
