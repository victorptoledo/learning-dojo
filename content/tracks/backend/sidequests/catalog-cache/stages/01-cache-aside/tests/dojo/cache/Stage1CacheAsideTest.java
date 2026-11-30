package dojo.cache;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.cache.Fakes.FakeStore;
import dojo.cache.Fakes.TestClock;
import java.time.Duration;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class Stage1CacheAsideTest {

    private final TestClock clock = new TestClock();
    private final FakeStore store = new FakeStore()
            .with("p1", "Kettle", 3_990)
            .with("p2", "Teapot", 2_450)
            .with("p3", "Mug", 890);
    private final CatalogCache cache = new CatalogCache(store, clock, 100);

    @Test
    void aMissLoadsAndAHitDoesNot() {
        assertEquals(Optional.of(new Product("p1", "Kettle", 3_990)), cache.get("p1"));
        assertEquals(Optional.of(new Product("p1", "Kettle", 3_990)), cache.get("p1"));
        assertEquals(Optional.of(new Product("p1", "Kettle", 3_990)), cache.get("p1"));
        assertEquals(List.of("p1"), store.loads);
        assertEquals(new Stats(2, 1, 1), cache.stats());
    }

    @Test
    void anEntryLivesSixtySeconds() {
        cache.get("p1");
        clock.advance(Duration.ofSeconds(59));
        cache.get("p1");
        assertEquals(1, store.loadsOf("p1"));
        clock.advance(Duration.ofSeconds(1));
        cache.get("p1");
        assertEquals(2, store.loadsOf("p1"));
        clock.advance(Duration.ofSeconds(59));
        cache.get("p1");
        assertEquals(2, store.loadsOf("p1"), "the reload starts a new 60 seconds");
    }

    @Test
    void aMissingProductIsCachedForTenSeconds() {
        assertEquals(Optional.empty(), cache.get("nope"));
        assertEquals(Optional.empty(), cache.get("nope"));
        assertEquals(1, store.loadsOf("nope"));
        clock.advance(Duration.ofSeconds(10));
        assertEquals(Optional.empty(), cache.get("nope"));
        assertEquals(2, store.loadsOf("nope"));
        assertEquals(new Stats(1, 2, 1), cache.stats());
    }

    @Test
    void theLeastRecentlyUsedEntryMakesRoom() {
        CatalogCache small = new CatalogCache(store, clock, 2);
        small.get("p1");
        small.get("p2");
        small.get("p1"); // p1 is now used more recently than p2
        small.get("p3"); // p2 goes
        assertEquals(2, small.stats().size());
        small.get("p1");
        small.get("p3");
        assertEquals(List.of("p1", "p2", "p3"), store.loads);
        small.get("p2");
        assertEquals(List.of("p1", "p2", "p3", "p2"), store.loads);
    }

    @Test
    void negativeEntriesTakeRoomToo() {
        CatalogCache small = new CatalogCache(store, clock, 1);
        small.get("p1");
        small.get("nope");
        small.get("p1");
        assertEquals(List.of("p1", "nope", "p1"), store.loads);
    }

    @Test
    void aCapacityBelowOneIsRefused() {
        assertThrows(IllegalArgumentException.class, () -> new CatalogCache(store, clock, 0));
    }

    @Test
    void aFailedLoadIsNotCached() {
        store.failWith(new IllegalStateException("database down"));
        assertThrows(IllegalStateException.class, () -> cache.get("p1"));
        store.failWith(null);
        assertEquals("Kettle", cache.get("p1").orElseThrow().name());
        assertEquals(2, store.loadsOf("p1"));
    }
}
