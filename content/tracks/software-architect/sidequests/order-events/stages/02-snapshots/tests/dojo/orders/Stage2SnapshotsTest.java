package dojo.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

class Stage2SnapshotsTest {

    static Money eur(long cents) {
        return new Money(cents, "EUR");
    }

    final EventStore store = new EventStore();
    final SnapshotStore snapshots = new SnapshotStore();
    final SnapshottingRepository repo = new SnapshottingRepository(store, snapshots, 10);

    /** Saves an order of 1 + adds events, in saves of `batch` events. */
    Order busyOrder(int adds, int batch) {
        Order order = Order.place("o-1", "ana");
        int pending = 1;
        for (int i = 0; i < adds; i++) {
            order.addLine("pen", 1, eur(200));
            if (++pending >= batch) {
                repo.save(order);
                pending = 0;
            }
        }
        repo.save(order);
        return order;
    }

    @Test
    void aSnapshotIsTakenEachTimeTheVersionCrossesAMultiple() {
        busyOrder(24, 1);
        assertEquals(25, store.version("o-1"));
        assertEquals(2, snapshots.writes);
        assertEquals(20, snapshots.latest("o-1").orElseThrow().version());
    }

    @Test
    void oneSaveCrossingSeveralMultiplesTakesOneSnapshot() {
        busyOrder(34, 35);
        assertEquals(35, store.version("o-1"));
        assertEquals(1, snapshots.writes);
        assertEquals(35, snapshots.latest("o-1").orElseThrow().version());
    }

    @Test
    void loadingReadsOnlyTheEventsAfterTheSnapshot() {
        Order original = busyOrder(24, 1);
        store.eventsRead = 0;
        Order loaded = repo.load("o-1");
        assertEquals(5, store.eventsRead);
        assertEquals(original.lines(), loaded.lines());
        assertEquals(List.of(new Line("pen", 24, eur(200))), loaded.lines());
        assertEquals(25, loaded.version());
        assertEquals(Order.Status.DRAFT, loaded.status());
    }

    @Test
    void anOrderWithoutSnapshotLoadsFromItsEvents() {
        Order order = Order.place("o-2", "bob");
        order.addLine("mug", 2, eur(800));
        repo.save(order);
        assertEquals(0, snapshots.writes);
        Order loaded = repo.load("o-2");
        assertEquals(List.of(new Line("mug", 2, eur(800))), loaded.lines());
        assertNull(repo.load("o-404"));
    }

    @Test
    void aLoadedOrderKeepsWorkingAndConcurrencyStillHolds() {
        busyOrder(24, 1);
        Order a = repo.load("o-1");
        Order b = repo.load("o-1");
        a.confirm();
        repo.save(a);
        b.cancel("duplicate");
        assertThrows(EventStore.ConcurrencyException.class, () -> repo.save(b));
        assertEquals(Order.Status.CONFIRMED, repo.load("o-1").status());
    }

    @Test
    void snapshotsOnlyMoveForward() {
        Order order = busyOrder(24, 1);
        snapshots.put(new Order.Snapshot("o-1", "ana", Order.Status.DRAFT, List.of(), 3));
        assertEquals(20, snapshots.latest("o-1").orElseThrow().version());
        assertTrue(snapshots.latest("o-9").isEmpty());
        assertThrows(IllegalArgumentException.class, () -> new SnapshottingRepository(store, snapshots, 0));
        order.addLine("pen", 1, eur(200));
        assertThrows(IllegalStateException.class, order::snapshot);
    }
}
