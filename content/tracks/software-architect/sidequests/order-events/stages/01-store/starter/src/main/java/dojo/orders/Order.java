package dojo.orders;

import dojo.orders.OrderEvent.LineAdded;
import dojo.orders.OrderEvent.LineRemoved;
import dojo.orders.OrderEvent.OrderCancelled;
import dojo.orders.OrderEvent.OrderConfirmed;
import dojo.orders.OrderEvent.OrderPlaced;
import dojo.orders.OrderEvent.OrderShipped;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The order aggregate, given: every change is recorded as an event, and the state is rebuilt by
 * applying them. A snapshot keeps the state at one version so a long stream need not be replayed.
 */
public final class Order {

    public enum Status { DRAFT, CONFIRMED, CANCELLED, SHIPPED }

    /** The whole state of an order at one version. */
    public record Snapshot(String id, String customer, Status status, List<Line> lines, int version) {

        public Snapshot {
            lines = List.copyOf(lines);
        }
    }

    public static final int MAX_LINES = 10;

    private String id;
    private String customer;
    private Status status;
    private final Map<String, Line> lines = new LinkedHashMap<>();
    private int version;
    private final List<OrderEvent> pending = new ArrayList<>();

    private Order() {}

    public static Order place(String id, String customer) {
        if (id == null || id.isBlank() || customer == null || customer.isBlank()) {
            throw new IllegalArgumentException("an order needs an id and a customer");
        }
        Order order = new Order();
        order.record(new OrderPlaced(id, customer));
        return order;
    }

    public static Order from(List<OrderEvent> history) {
        if (history.isEmpty() || !(history.get(0) instanceof OrderPlaced)) {
            throw new IllegalArgumentException("a history starts with OrderPlaced");
        }
        Order order = new Order();
        for (OrderEvent event : history) {
            order.apply(event);
        }
        return order;
    }

    /** Rebuilds an order from a snapshot and the events recorded after it. */
    public static Order from(Snapshot snapshot, List<OrderEvent> later) {
        Order order = new Order();
        order.id = snapshot.id();
        order.customer = snapshot.customer();
        order.status = snapshot.status();
        for (Line line : snapshot.lines()) {
            order.lines.put(line.sku(), line);
        }
        order.version = snapshot.version();
        for (OrderEvent event : later) {
            order.apply(event);
        }
        return order;
    }

    /** The state as a snapshot; only for an order without pending events. */
    public Snapshot snapshot() {
        if (!pending.isEmpty()) {
            throw new IllegalStateException("save the pending events before taking a snapshot");
        }
        return new Snapshot(id, customer, status, lines(), version);
    }

    public void addLine(String sku, int quantity, Money unitPrice) {
        requireStatus(Status.DRAFT, "add a line");
        if (quantity <= 0) {
            throw new IllegalArgumentException("quantity must be positive");
        }
        Line existing = lines.get(sku);
        if (existing != null && !existing.unitPrice().equals(unitPrice)) {
            throw new IllegalArgumentException(sku + " is already in the order at another price");
        }
        if (existing == null && lines.size() == MAX_LINES) {
            throw new IllegalStateException("an order has at most " + MAX_LINES + " lines");
        }
        if (!lines.isEmpty() && !lines.values().iterator().next().unitPrice().currency().equals(unitPrice.currency())) {
            throw new IllegalArgumentException("all lines of an order share one currency");
        }
        record(new LineAdded(id, sku, quantity, unitPrice));
    }

    public void removeLine(String sku) {
        requireStatus(Status.DRAFT, "remove a line");
        if (!lines.containsKey(sku)) {
            throw new IllegalArgumentException(sku + " is not in the order");
        }
        record(new LineRemoved(id, sku));
    }

    public void confirm() {
        requireStatus(Status.DRAFT, "confirm");
        if (lines.isEmpty()) {
            throw new IllegalStateException("an empty order cannot be confirmed");
        }
        record(new OrderConfirmed(id, total()));
    }

    public void cancel(String reason) {
        if (status != Status.DRAFT && status != Status.CONFIRMED) {
            throw new IllegalStateException("cannot cancel a " + status + " order");
        }
        record(new OrderCancelled(id, reason));
    }

    public void markShipped() {
        requireStatus(Status.CONFIRMED, "ship");
        record(new OrderShipped(id));
    }

    public String id() {
        return id;
    }

    public String customer() {
        return customer;
    }

    public Status status() {
        return status;
    }

    public List<Line> lines() {
        return List.copyOf(lines.values());
    }

    public Money total() {
        if (lines.isEmpty()) {
            return null;
        }
        Money total = Money.zero(lines.values().iterator().next().unitPrice().currency());
        for (Line line : lines.values()) {
            total = total.plus(line.unitPrice().times(line.quantity()));
        }
        return total;
    }

    public int version() {
        return version;
    }

    public List<OrderEvent> pullEvents() {
        List<OrderEvent> events = List.copyOf(pending);
        pending.clear();
        return events;
    }

    private void requireStatus(Status expected, String action) {
        if (status != expected) {
            throw new IllegalStateException("cannot " + action + " in a " + status + " order");
        }
    }

    private void record(OrderEvent event) {
        apply(event);
        pending.add(event);
    }

    private void apply(OrderEvent event) {
        switch (event) {
            case OrderPlaced e -> {
                id = e.orderId();
                customer = e.customer();
                status = Status.DRAFT;
            }
            case LineAdded e -> {
                Line old = lines.get(e.sku());
                int quantity = old == null ? e.quantity() : old.quantity() + e.quantity();
                lines.put(e.sku(), new Line(e.sku(), quantity, e.unitPrice()));
            }
            case LineRemoved e -> lines.remove(e.sku());
            case OrderConfirmed e -> status = Status.CONFIRMED;
            case OrderCancelled e -> status = Status.CANCELLED;
            case OrderShipped e -> status = Status.SHIPPED;
        }
        version++;
    }
}
