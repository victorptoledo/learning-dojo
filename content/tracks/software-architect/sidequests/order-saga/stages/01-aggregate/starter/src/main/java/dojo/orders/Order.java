package dojo.orders;

import java.util.List;

/** The order aggregate: every change is an event, and the state is rebuilt by applying them. See README.md. */
public final class Order {

    public enum Status { DRAFT, CONFIRMED, CANCELLED, SHIPPED }

    public static final int MAX_LINES = 10;

    public static Order place(String id, String customer) {
        throw new UnsupportedOperationException("todo: write place");
    }

    public static Order from(List<OrderEvent> history) {
        throw new UnsupportedOperationException("todo: write from");
    }

    public void addLine(String sku, int quantity, Money unitPrice) {
        throw new UnsupportedOperationException("todo: write addLine");
    }

    public void removeLine(String sku) {
        throw new UnsupportedOperationException("todo: write removeLine");
    }

    public void confirm() {
        throw new UnsupportedOperationException("todo: write confirm");
    }

    public void cancel(String reason) {
        throw new UnsupportedOperationException("todo: write cancel");
    }

    public void markShipped() {
        throw new UnsupportedOperationException("todo: write markShipped");
    }

    public String id() {
        throw new UnsupportedOperationException("todo: write id");
    }

    public String customer() {
        throw new UnsupportedOperationException("todo: write customer");
    }

    public Status status() {
        throw new UnsupportedOperationException("todo: write status");
    }

    public List<Line> lines() {
        throw new UnsupportedOperationException("todo: write lines");
    }

    public Money total() {
        throw new UnsupportedOperationException("todo: write total");
    }

    public int version() {
        throw new UnsupportedOperationException("todo: write version");
    }

    public List<OrderEvent> pullEvents() {
        throw new UnsupportedOperationException("todo: write pullEvents");
    }
}
