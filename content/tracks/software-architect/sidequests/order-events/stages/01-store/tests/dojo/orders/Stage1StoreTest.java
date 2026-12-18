package dojo.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.orders.EventStore.ConcurrencyException;
import dojo.orders.EventStore.StoredEvent;
import dojo.orders.OrderEvent.LineAdded;
import dojo.orders.OrderEvent.OrderConfirmed;
import dojo.orders.OrderEvent.OrderPlaced;
import java.util.List;
import org.junit.jupiter.api.Test;

class Stage1StoreTest {

    static Money eur(long cents) {
        return new Money(cents, "EUR");
    }

    @Test
    void streamsAreVersionedAndTheLogIsGlobal() {
        EventStore store = new EventStore();
        assertEquals(0, store.version("o-1"));
        assertEquals(2, store.append("o-1", 0, List.of(new OrderPlaced("o-1", "ana"), new LineAdded("o-1", "book", 1, eur(1500)))));
        assertEquals(1, store.append("o-2", 0, List.of(new OrderPlaced("o-2", "bob"))));
        assertEquals(3, store.append("o-1", 2, List.of(new OrderConfirmed("o-1", eur(1500)))));
        assertEquals(List.of(new OrderPlaced("o-1", "ana"), new LineAdded("o-1", "book", 1, eur(1500)), new OrderConfirmed("o-1", eur(1500))),
                store.load("o-1", 0));
        assertEquals(List.of(
                new StoredEvent("o-2", 1, 3, new OrderPlaced("o-2", "bob")),
                new StoredEvent("o-1", 3, 4, new OrderConfirmed("o-1", eur(1500)))), store.readAll(2));
        assertEquals(List.of(), store.readAll(4));
        assertEquals(List.of(), store.load("nope", 0));
        assertEquals(List.of(new OrderConfirmed("o-1", eur(1500))), store.load("o-1", 2));
        assertEquals(3 + 1, store.eventsRead);
    }

    @Test
    void aStaleWriterIsRefusedAndNothingIsWritten() {
        EventStore store = new EventStore();
        store.append("o-1", 0, List.of(new OrderPlaced("o-1", "ana")));
        ConcurrencyException e = assertThrows(ConcurrencyException.class,
                () -> store.append("o-1", 0, List.of(new OrderPlaced("o-1", "ana"))));
        assertEquals("o-1 is at version 1, not 0", e.getMessage());
        assertThrows(IllegalArgumentException.class,
                () -> store.append("o-1", 1, List.of(new LineAdded("o-1", "a", 1, eur(1)), new LineAdded("o-9", "b", 1, eur(1)))));
        assertEquals(1, store.version("o-1"));
        assertEquals(1, store.readAll(0).size());
    }

    @Test
    void theRepositorySavesOnlyNewEvents() {
        EventStore store = new EventStore();
        OrderRepository repo = new OrderRepository(store);
        Order order = Order.place("o-1", "ana");
        order.addLine("book", 2, eur(1500));
        repo.save(order);
        assertEquals(2, store.version("o-1"));
        repo.save(order);
        assertEquals(2, store.version("o-1"));
        Order loaded = repo.load("o-1");
        loaded.confirm();
        repo.save(loaded);
        assertEquals(Order.Status.CONFIRMED, repo.load("o-1").status());
        assertEquals(3, store.version("o-1"));
        assertNull(repo.load("o-404"));
    }

    @Test
    void twoEditorsOfOneOrder() {
        EventStore store = new EventStore();
        OrderRepository repo = new OrderRepository(store);
        Order order = Order.place("o-1", "ana");
        order.addLine("book", 1, eur(1500));
        repo.save(order);
        Order first = repo.load("o-1");
        Order second = repo.load("o-1");
        first.addLine("pen", 1, eur(300));
        repo.save(first);
        second.cancel("duplicate");
        assertThrows(ConcurrencyException.class, () -> repo.save(second));
        Order retry = repo.load("o-1");
        retry.cancel("duplicate");
        repo.save(retry);
        assertEquals(4, store.version("o-1"));
        assertEquals(Order.Status.CANCELLED, repo.load("o-1").status());
    }
}
