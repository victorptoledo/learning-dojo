package dojo.orders;

/** The repository of the order aggregate, on top of the event store. See README.md. */
public final class OrderRepository {

    public OrderRepository(EventStore store) {
        throw new UnsupportedOperationException("todo: keep the store");
    }

    public Order load(String id) {
        throw new UnsupportedOperationException("todo: write load");
    }

    public void save(Order order) {
        throw new UnsupportedOperationException("todo: write save");
    }
}
