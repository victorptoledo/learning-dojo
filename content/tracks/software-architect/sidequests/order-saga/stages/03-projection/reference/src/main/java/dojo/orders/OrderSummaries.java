package dojo.orders;

import dojo.orders.EventStore.StoredEvent;
import dojo.orders.OrderEvent.LineAdded;
import dojo.orders.OrderEvent.LineRemoved;
import dojo.orders.OrderEvent.OrderCancelled;
import dojo.orders.OrderEvent.OrderConfirmed;
import dojo.orders.OrderEvent.OrderPlaced;
import dojo.orders.OrderEvent.OrderShipped;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/** A read model built from the event log: idempotent, in order, and rebuildable from scratch. See README.md. */
public final class OrderSummaries {

    public record Summary(String orderId, String customer, String status, int items, Money total) {}

    private final Map<String, Summary> summaries = new TreeMap<>();
    private final Map<String, Map<String, Line>> lines = new HashMap<>();
    private final Map<String, Long> revenue = new TreeMap<>();
    private long checkpoint;
    public int applied;

    public long checkpoint() {
        return checkpoint;
    }

    public void handle(StoredEvent stored) {
        if (stored.position() <= checkpoint) {
            return;
        }
        if (stored.position() != checkpoint + 1) {
            throw new IllegalStateException("gap: expected position " + (checkpoint + 1) + ", got " + stored.position());
        }
        String id = stored.streamId();
        Summary s = summaries.get(id);
        switch (stored.event()) {
            case OrderPlaced e -> {
                lines.put(id, new LinkedHashMap<>());
                summaries.put(id, new Summary(id, e.customer(), "DRAFT", 0, null));
            }
            case LineAdded e -> {
                lines.get(id).merge(e.sku(), new Line(e.sku(), e.quantity(), e.unitPrice()),
                        (old, add) -> new Line(old.sku(), old.quantity() + add.quantity(), old.unitPrice()));
                summaries.put(id, withLines(s));
            }
            case LineRemoved e -> {
                lines.get(id).remove(e.sku());
                summaries.put(id, withLines(s));
            }
            case OrderConfirmed e -> summaries.put(id, new Summary(id, s.customer(), "CONFIRMED", s.items(), e.total()));
            case OrderCancelled e -> summaries.put(id, new Summary(id, s.customer(), "CANCELLED", s.items(), s.total()));
            case OrderShipped e -> {
                summaries.put(id, new Summary(id, s.customer(), "SHIPPED", s.items(), s.total()));
                revenue.merge(s.total().currency(), s.total().cents(), Long::sum);
            }
        }
        checkpoint = stored.position();
        applied++;
    }

    private Summary withLines(Summary s) {
        int items = 0;
        Money total = null;
        for (Line line : lines.get(s.orderId()).values()) {
            items += line.quantity();
            Money amount = line.unitPrice().times(line.quantity());
            total = total == null ? amount : total.plus(amount);
        }
        return new Summary(s.orderId(), s.customer(), s.status(), items, total);
    }

    public void catchUp(EventStore store) {
        for (StoredEvent stored : store.readAll(checkpoint)) {
            handle(stored);
        }
    }

    public Summary summary(String orderId) {
        return summaries.get(orderId);
    }

    public List<Summary> openOrders(String customer) {
        return summaries.values().stream()
                .filter(s -> s.customer().equals(customer))
                .filter(s -> s.status().equals("DRAFT") || s.status().equals("CONFIRMED"))
                .toList();
    }

    public Map<String, Long> revenue() {
        return Map.copyOf(revenue);
    }
}
