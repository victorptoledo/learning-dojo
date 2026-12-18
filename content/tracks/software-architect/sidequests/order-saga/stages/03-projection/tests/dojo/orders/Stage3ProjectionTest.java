package dojo.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.orders.EventStore.StoredEvent;
import dojo.orders.OrderSummaries.Summary;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class Stage3ProjectionTest {

    static Money eur(long cents) {
        return new Money(cents, "EUR");
    }

    static EventStore history() {
        EventStore store = new EventStore();
        OrderRepository repo = new OrderRepository(store);
        Order a = Order.place("o-1", "ana");
        a.addLine("book", 2, eur(1500));
        a.addLine("pen", 3, eur(200));
        a.addLine("book", 1, eur(1500));
        repo.save(a);
        Order b = Order.place("o-2", "ana");
        b.addLine("mug", 1, new Money(900, "USD"));
        b.confirm();
        b.markShipped();
        repo.save(b);
        Order c = Order.place("o-3", "bob");
        c.addLine("tea", 4, eur(450));
        c.confirm();
        repo.save(c);
        Order a2 = repo.load("o-1");
        a2.removeLine("pen");
        a2.confirm();
        repo.save(a2);
        Order c2 = repo.load("o-3");
        c2.cancel("out of stock");
        repo.save(c2);
        return store;
    }

    @Test
    void theReadModelAnswersWhatTheAggregateCannot() {
        EventStore store = history();
        OrderSummaries view = new OrderSummaries();
        view.catchUp(store);
        assertEquals(new Summary("o-1", "ana", "CONFIRMED", 3, eur(4500)), view.summary("o-1"));
        assertEquals(new Summary("o-2", "ana", "SHIPPED", 1, new Money(900, "USD")), view.summary("o-2"));
        assertEquals(new Summary("o-3", "bob", "CANCELLED", 4, eur(1800)), view.summary("o-3"));
        assertEquals(List.of(view.summary("o-1")), view.openOrders("ana"));
        assertEquals(List.of(), view.openOrders("bob"));
        assertEquals(Map.of("USD", 900L), view.revenue());
        assertEquals(store.readAll(0).size(), view.checkpoint());
        assertNull(view.summary("o-9"));
    }

    @Test
    void aSummaryFollowsTheLinesWhileADraft() {
        EventStore store = new EventStore();
        OrderRepository repo = new OrderRepository(store);
        Order order = Order.place("o-1", "ana");
        order.addLine("pen", 2, eur(200));
        repo.save(order);
        OrderSummaries view = new OrderSummaries();
        view.catchUp(store);
        assertEquals(new Summary("o-1", "ana", "DRAFT", 2, eur(400)), view.summary("o-1"));
        Order again = repo.load("o-1");
        again.removeLine("pen");
        repo.save(again);
        view.catchUp(store);
        assertEquals(new Summary("o-1", "ana", "DRAFT", 0, null), view.summary("o-1"));
    }

    @Test
    void redeliveredEventsAreIgnored() {
        EventStore store = history();
        OrderSummaries view = new OrderSummaries();
        List<StoredEvent> all = store.readAll(0);
        for (StoredEvent e : all.subList(0, 5)) {
            view.handle(e);
        }
        for (StoredEvent e : all) {
            view.handle(e);
        }
        view.handle(all.get(2));
        view.catchUp(store);
        assertEquals(all.size(), view.applied);
        assertEquals(eur(4500), view.summary("o-1").total());
    }

    @Test
    void aGapIsAnError() {
        EventStore store = history();
        OrderSummaries view = new OrderSummaries();
        List<StoredEvent> all = store.readAll(0);
        view.handle(all.get(0));
        IllegalStateException e = assertThrows(IllegalStateException.class, () -> view.handle(all.get(2)));
        assertEquals("gap: expected position 2, got 3", e.getMessage());
        assertEquals(1, view.checkpoint());
    }

    @Test
    void aReadModelCanBeRebuiltFromScratch() {
        EventStore store = history();
        OrderSummaries live = new OrderSummaries();
        for (StoredEvent e : store.readAll(0)) {
            live.handle(e);
        }
        OrderSummaries rebuilt = new OrderSummaries();
        rebuilt.catchUp(store);
        for (String id : List.of("o-1", "o-2", "o-3")) {
            assertEquals(live.summary(id), rebuilt.summary(id));
        }
        assertEquals(live.revenue(), rebuilt.revenue());
    }
}
