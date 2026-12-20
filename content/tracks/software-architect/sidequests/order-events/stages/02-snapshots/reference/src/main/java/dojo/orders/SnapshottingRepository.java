package dojo.orders;

import java.util.List;
import java.util.Optional;

/** An order repository that loads from the latest snapshot and takes one every N events. See README.md. */
public final class SnapshottingRepository {

    private final EventStore store;
    private final SnapshotStore snapshots;
    private final int every;

    public SnapshottingRepository(EventStore store, SnapshotStore snapshots, int every) {
        if (every < 1) {
            throw new IllegalArgumentException("snapshot every 1 event or more");
        }
        this.store = store;
        this.snapshots = snapshots;
        this.every = every;
    }

    public Order load(String id) {
        Optional<Order.Snapshot> snapshot = snapshots.latest(id);
        if (snapshot.isPresent()) {
            return Order.from(snapshot.get(), store.load(id, snapshot.get().version()));
        }
        List<OrderEvent> history = store.load(id, 0);
        return history.isEmpty() ? null : Order.from(history);
    }

    public void save(Order order) {
        List<OrderEvent> events = order.pullEvents();
        if (events.isEmpty()) {
            return;
        }
        int before = order.version() - events.size();
        int after = store.append(order.id(), before, events);
        if (after / every > before / every) {
            snapshots.put(order.snapshot());
        }
    }
}
