package dojo.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.orders.OrderEvent.LineAdded;
import dojo.orders.OrderEvent.LineRemoved;
import dojo.orders.OrderEvent.OrderCancelled;
import dojo.orders.OrderEvent.OrderConfirmed;
import dojo.orders.OrderEvent.OrderPlaced;
import dojo.orders.OrderEvent.OrderShipped;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class Stage1AggregateTest {

    static Money eur(long cents) {
        return new Money(cents, "EUR");
    }

    @Test
    void moneyIsAValue() {
        assertEquals(eur(750), eur(250).plus(eur(500)));
        assertEquals(eur(1500), eur(500).times(3));
        assertEquals(eur(0), Money.zero("EUR"));
        assertThrows(IllegalArgumentException.class, () -> eur(1).plus(new Money(1, "USD")));
        assertThrows(IllegalArgumentException.class, () -> new Money(1, "eur"));
        assertThrows(IllegalArgumentException.class, () -> eur(-1));
        assertThrows(IllegalArgumentException.class, () -> eur(1).times(-2));
    }

    @Test
    void everyChangeIsAnEvent() {
        Order order = Order.place("o-1", "ana");
        order.addLine("book", 2, eur(1500));
        order.addLine("pen", 1, eur(300));
        order.addLine("book", 1, eur(1500));
        order.removeLine("pen");
        order.confirm();
        assertEquals(List.of(
                new OrderPlaced("o-1", "ana"),
                new LineAdded("o-1", "book", 2, eur(1500)),
                new LineAdded("o-1", "pen", 1, eur(300)),
                new LineAdded("o-1", "book", 1, eur(1500)),
                new LineRemoved("o-1", "pen"),
                new OrderConfirmed("o-1", eur(4500))), order.pullEvents());
        assertEquals(List.of(), order.pullEvents());
        assertEquals(List.of(new Line("book", 3, eur(1500))), order.lines());
        assertEquals(Order.Status.CONFIRMED, order.status());
        assertEquals(6, order.version());
    }

    @Test
    void theStateIsWhatTheEventsAddUpTo() {
        Order order = Order.place("o-2", "bob");
        order.addLine("mug", 2, eur(800));
        order.addLine("tea", 3, eur(450));
        order.confirm();
        order.markShipped();
        Order copy = Order.from(order.pullEvents());
        assertEquals("o-2", copy.id());
        assertEquals("bob", copy.customer());
        assertEquals(Order.Status.SHIPPED, copy.status());
        assertEquals(order.lines(), copy.lines());
        assertEquals(eur(2950), copy.total());
        assertEquals(5, copy.version());
        assertEquals(List.of(), copy.pullEvents());
        assertThrows(IllegalArgumentException.class, () -> Order.from(List.of()));
        assertThrows(IllegalArgumentException.class, () -> Order.from(List.of(new OrderShipped("x"))));
    }

    @Test
    void invariantsLiveInTheAggregate() {
        Order order = Order.place("o-3", "carla");
        assertNull(order.total());
        assertThrows(IllegalStateException.class, order::confirm);
        assertThrows(IllegalArgumentException.class, () -> order.addLine("book", 0, eur(100)));
        order.addLine("book", 1, eur(1500));
        assertThrows(IllegalArgumentException.class, () -> order.addLine("book", 1, eur(1400)));
        assertThrows(IllegalArgumentException.class, () -> order.addLine("cup", 1, new Money(900, "USD")));
        assertThrows(IllegalArgumentException.class, () -> order.removeLine("cup"));
        for (int i = 1; i < Order.MAX_LINES; i++) {
            order.addLine("item" + i, 1, eur(100));
        }
        assertThrows(IllegalStateException.class, () -> order.addLine("one-too-many", 1, eur(100)));
        order.addLine("book", 1, eur(1500));
        assertEquals(1 + 1 + 9 + 1, order.pullEvents().size());
    }

    @Test
    void theLifecycleIsGuarded() {
        Order order = Order.place("o-4", "dan");
        order.addLine("book", 1, eur(1500));
        assertThrows(IllegalStateException.class, order::markShipped);
        order.confirm();
        assertThrows(IllegalStateException.class, () -> order.addLine("pen", 1, eur(100)));
        assertThrows(IllegalStateException.class, order::confirm);
        order.cancel("changed my mind");
        assertThrows(IllegalStateException.class, () -> order.cancel("again"));
        assertThrows(IllegalStateException.class, order::markShipped);
        List<OrderEvent> events = new ArrayList<>(order.pullEvents());
        assertEquals(new OrderCancelled("o-4", "changed my mind"), events.get(events.size() - 1));
        assertThrows(IllegalArgumentException.class, () -> Order.place("", "x"));
    }

    @Test
    void aShippedOrderCannotBeCancelled() {
        Order order = Order.place("o-5", "eve");
        order.addLine("book", 1, eur(1500));
        order.confirm();
        order.markShipped();
        assertThrows(IllegalStateException.class, () -> order.cancel("too late"));
    }
}
