package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Naive: the states are sealed records and the transitions are delegated, but describe() asks
 * the state what it is with instanceof. The structure tests must catch it.
 */
public class Order {
    private final String id;
    private OrderState state;
    private final List<OrderState> history = new ArrayList<>();

    public Order(String id, long totalCents) {
        this.id = id;
        moveTo(new Created(totalCents));
    }

    public void pay() {
        moveTo(state.pay());
    }

    public void ship(String tracking) {
        moveTo(state.ship(tracking));
    }

    public void deliver() {
        moveTo(state.deliver());
    }

    public void cancel(String reason) {
        moveTo(state.cancel(reason));
    }

    public OrderState state() {
        return state;
    }

    public List<OrderState> history() {
        return List.copyOf(history);
    }

    public String status() {
        return state.name().toUpperCase(Locale.ROOT);
    }

    public String describe() {
        if (state instanceof Paid paid) {
            return id + ": paid " + money(paid.totalCents());
        } else if (state instanceof Shipped shipped) {
            return id + ": shipped with " + shipped.tracking();
        } else if (state instanceof Delivered delivered) {
            return id + ": delivered with " + delivered.tracking();
        } else if (state instanceof Cancelled cancelled) {
            return id + ": cancelled (" + cancelled.reason() + "), refunded " + money(cancelled.refundedCents());
        }
        return id + ": created";
    }

    private void moveTo(OrderState next) {
        state = next;
        history.add(next);
    }

    private static String money(long cents) {
        return "%d.%02d".formatted(cents / 100, cents % 100);
    }
}
