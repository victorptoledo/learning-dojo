package dojo.orders;

import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

/** Keeps the latest snapshot of each order. See README.md. */
public final class SnapshotStore {

    private final Map<String, Order.Snapshot> latest = new HashMap<>();
    public int writes;

    public void put(Order.Snapshot snapshot) {
        Order.Snapshot current = latest.get(snapshot.id());
        if (current != null && current.version() >= snapshot.version()) {
            return;
        }
        latest.put(snapshot.id(), snapshot);
        writes++;
    }

    public Optional<Order.Snapshot> latest(String orderId) {
        return Optional.ofNullable(latest.get(orderId));
    }
}
