package dojo.orders;

import dojo.orders.OrderEvent.LineAdded;
import dojo.orders.OrderEvent.LineRemoved;
import dojo.orders.OrderEvent.OrderCancelled;
import dojo.orders.OrderEvent.OrderConfirmed;
import dojo.orders.OrderEvent.OrderPlaced;
import dojo.orders.OrderEvent.OrderShipped;
import java.util.HashMap;
import java.util.Map;
import java.util.function.UnaryOperator;

/** Turns events into stored records and back, upcasting records written by older versions. See README.md. */
public final class EventCodec {

    /** An event as stored: its type, the schema version it was written with, and its fields as text. */
    public record RawEvent(String type, int version, Map<String, String> data) {

        public RawEvent {
            data = Map.copyOf(data);
        }
    }

    public static final Map<String, Integer> CURRENT = Map.of(
            "OrderPlaced", 2, "LineAdded", 3, "LineRemoved", 1, "OrderConfirmed", 1, "OrderCancelled", 1, "OrderShipped", 1);

    private static final Map<String, UnaryOperator<Map<String, String>>> UPCASTERS = Map.of(
            "OrderPlaced/1", d -> rename(d, "customerName", "customer"),
            "LineAdded/1", d -> rename(d, "qty", "quantity"),
            "LineAdded/2", d -> {
                Map<String, String> next = rename(d, "priceCents", "cents");
                next.put("currency", "EUR");
                return next;
            });

    private EventCodec() {}

    private static Map<String, String> rename(Map<String, String> data, String from, String to) {
        Map<String, String> next = new HashMap<>(data);
        String value = next.remove(from);
        if (value == null) {
            throw new IllegalArgumentException("missing field " + from);
        }
        next.put(to, value);
        return next;
    }

    public static RawEvent encode(OrderEvent event) {
        Map<String, String> d = new HashMap<>();
        d.put("orderId", event.orderId());
        String type = switch (event) {
            case OrderPlaced e -> {
                d.put("customer", e.customer());
                yield "OrderPlaced";
            }
            case LineAdded e -> {
                d.put("sku", e.sku());
                d.put("quantity", String.valueOf(e.quantity()));
                d.put("cents", String.valueOf(e.unitPrice().cents()));
                d.put("currency", e.unitPrice().currency());
                yield "LineAdded";
            }
            case LineRemoved e -> {
                d.put("sku", e.sku());
                yield "LineRemoved";
            }
            case OrderConfirmed e -> {
                d.put("cents", String.valueOf(e.total().cents()));
                d.put("currency", e.total().currency());
                yield "OrderConfirmed";
            }
            case OrderCancelled e -> {
                d.put("reason", e.reason());
                yield "OrderCancelled";
            }
            case OrderShipped e -> "OrderShipped";
        };
        return new RawEvent(type, CURRENT.get(type), d);
    }

    public static RawEvent upcast(RawEvent raw) {
        Integer current = CURRENT.get(raw.type());
        if (current == null) {
            throw new IllegalArgumentException("unknown event type " + raw.type());
        }
        if (raw.version() > current || raw.version() < 1) {
            throw new IllegalStateException(raw.type() + " v" + raw.version() + " was written by a newer version");
        }
        RawEvent event = raw;
        while (event.version() < current) {
            UnaryOperator<Map<String, String>> step = UPCASTERS.get(event.type() + "/" + event.version());
            event = new RawEvent(event.type(), event.version() + 1, step.apply(event.data()));
        }
        return event;
    }

    public static OrderEvent decode(RawEvent raw) {
        RawEvent e = upcast(raw);
        Map<String, String> d = e.data();
        String id = field(d, "orderId");
        return switch (e.type()) {
            case "OrderPlaced" -> new OrderPlaced(id, field(d, "customer"));
            case "LineAdded" -> new LineAdded(id, field(d, "sku"), Integer.parseInt(field(d, "quantity")), money(d));
            case "LineRemoved" -> new LineRemoved(id, field(d, "sku"));
            case "OrderConfirmed" -> new OrderConfirmed(id, money(d));
            case "OrderCancelled" -> new OrderCancelled(id, field(d, "reason"));
            case "OrderShipped" -> new OrderShipped(id);
            default -> throw new IllegalArgumentException("unknown event type " + e.type());
        };
    }

    private static String field(Map<String, String> data, String name) {
        String value = data.get(name);
        if (value == null) {
            throw new IllegalArgumentException("missing field " + name);
        }
        return value;
    }

    private static Money money(Map<String, String> data) {
        return new Money(Long.parseLong(field(data, "cents")), field(data, "currency"));
    }
}
