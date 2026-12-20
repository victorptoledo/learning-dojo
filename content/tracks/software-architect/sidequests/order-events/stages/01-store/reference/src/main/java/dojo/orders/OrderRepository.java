package dojo.orders;

import java.util.List;

/** The repository of the order aggregate, on top of the event store. See README.md. */
public final class OrderRepository {

    private final EventStore store;

    public OrderRepository(EventStore store) {
        this.store = store;
    }

    public Order load(String id) {
        List<OrderEvent> history = store.load(id, 0);
        return history.isEmpty() ? null : Order.from(history);
    }

    public void save(Order order) {
        List<OrderEvent> events = order.pullEvents();
        if (events.isEmpty()) {
            return;
        }
        store.append(order.id(), order.version() - events.size(), events);
    }
}
