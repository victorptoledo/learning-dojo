package dojo.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.orders.EventCodec.RawEvent;
import dojo.orders.OrderEvent.LineAdded;
import dojo.orders.OrderEvent.LineRemoved;
import dojo.orders.OrderEvent.OrderCancelled;
import dojo.orders.OrderEvent.OrderConfirmed;
import dojo.orders.OrderEvent.OrderPlaced;
import dojo.orders.OrderEvent.OrderShipped;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class Stage3UpcastingTest {

    static Money eur(long cents) {
        return new Money(cents, "EUR");
    }

    @Test
    void eventsAreStoredWithTheirCurrentVersion() {
        assertEquals(new RawEvent("LineAdded", 3, Map.of("orderId", "o-1", "sku", "pen", "quantity", "2", "cents", "200", "currency", "USD")),
                EventCodec.encode(new LineAdded("o-1", "pen", 2, new Money(200, "USD"))));
        assertEquals(new RawEvent("OrderPlaced", 2, Map.of("orderId", "o-1", "customer", "ana")), EventCodec.encode(new OrderPlaced("o-1", "ana")));
        assertEquals(new RawEvent("OrderShipped", 1, Map.of("orderId", "o-1")), EventCodec.encode(new OrderShipped("o-1")));
    }

    @Test
    void everyEventSurvivesARoundTrip() {
        List<OrderEvent> events = List.of(new OrderPlaced("o-1", "ana"), new LineAdded("o-1", "book", 3, eur(1500)), new LineRemoved("o-1", "book"),
                new OrderConfirmed("o-1", eur(4500)), new OrderCancelled("o-1", "changed my mind"), new OrderShipped("o-1"));
        for (OrderEvent event : events) {
            assertEquals(event, EventCodec.decode(EventCodec.encode(event)));
        }
    }

    @Test
    void oldRecordsAreUpcastStepByStep() {
        RawEvent v1 = new RawEvent("LineAdded", 1, Map.of("orderId", "o-1", "sku", "pen", "qty", "4", "priceCents", "250"));
        assertEquals(new RawEvent("LineAdded", 3, Map.of("orderId", "o-1", "sku", "pen", "quantity", "4", "cents", "250", "currency", "EUR")),
                EventCodec.upcast(v1));
        assertEquals(new LineAdded("o-1", "pen", 4, eur(250)), EventCodec.decode(v1));
        RawEvent v2 = new RawEvent("LineAdded", 2, Map.of("orderId", "o-1", "sku", "pen", "quantity", "1", "priceCents", "99"));
        assertEquals(new LineAdded("o-1", "pen", 1, eur(99)), EventCodec.decode(v2));
        assertEquals(new OrderPlaced("o-1", "ana"), EventCodec.decode(new RawEvent("OrderPlaced", 1, Map.of("orderId", "o-1", "customerName", "ana"))));
        RawEvent current = EventCodec.encode(new OrderShipped("o-1"));
        assertEquals(current, EventCodec.upcast(current));
    }

    @Test
    void anOldStreamStillRebuildsTheOrder() {
        List<RawEvent> stored = List.of(
                new RawEvent("OrderPlaced", 1, Map.of("orderId", "o-7", "customerName", "bob")),
                new RawEvent("LineAdded", 1, Map.of("orderId", "o-7", "sku", "mug", "qty", "2", "priceCents", "800")),
                new RawEvent("LineAdded", 3, Map.of("orderId", "o-7", "sku", "tea", "quantity", "1", "cents", "450", "currency", "EUR")),
                new RawEvent("OrderConfirmed", 1, Map.of("orderId", "o-7", "cents", "2050", "currency", "EUR")));
        Order order = Order.from(stored.stream().map(EventCodec::decode).toList());
        assertEquals(Order.Status.CONFIRMED, order.status());
        assertEquals(eur(2050), order.total());
        assertEquals("bob", order.customer());
    }

    @Test
    void whatCannotBeReadIsRefused() {
        assertThrows(IllegalArgumentException.class, () -> EventCodec.decode(new RawEvent("OrderLost", 1, Map.of("orderId", "x"))));
        IllegalStateException e = assertThrows(IllegalStateException.class,
                () -> EventCodec.decode(new RawEvent("LineAdded", 4, Map.of("orderId", "x"))));
        assertEquals("LineAdded v4 was written by a newer version", e.getMessage());
        assertThrows(IllegalArgumentException.class, () -> EventCodec.decode(new RawEvent("LineAdded", 1, Map.of("orderId", "x", "sku", "a"))));
        assertThrows(IllegalArgumentException.class, () -> EventCodec.decode(new RawEvent("OrderCancelled", 1, Map.of("orderId", "x"))));
    }
}
