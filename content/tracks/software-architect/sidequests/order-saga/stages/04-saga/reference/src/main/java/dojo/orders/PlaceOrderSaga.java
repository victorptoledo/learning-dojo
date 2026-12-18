package dojo.orders;

import dojo.orders.Services.Inventory;
import dojo.orders.Services.Payments;
import dojo.orders.Services.Shipping;
import dojo.orders.Services.StepFailed;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

/** Orchestrates reserve, charge and ship for a confirmed order, compensating in reverse on failure. See README.md. */
public final class PlaceOrderSaga {

    public enum Outcome { COMPLETED, COMPENSATED, STUCK }

    public record Result(Outcome outcome, List<String> log) {}

    private record Compensation(String name, Runnable action) {}

    private final Inventory inventory;
    private final Payments payments;
    private final Shipping shipping;
    private final int maxAttempts;
    private final Map<String, Result> results = new HashMap<>();
    private final List<String> deadLetters = new ArrayList<>();

    public PlaceOrderSaga(Inventory inventory, Payments payments, Shipping shipping, int maxAttempts) {
        if (maxAttempts < 1) {
            throw new IllegalArgumentException("maxAttempts must be at least 1");
        }
        this.inventory = inventory;
        this.payments = payments;
        this.shipping = shipping;
        this.maxAttempts = maxAttempts;
    }

    public List<String> deadLetters() {
        return List.copyOf(deadLetters);
    }

    public Result run(Order order) {
        Result done = results.get(order.id());
        if (done != null) {
            return done;
        }
        if (order.status() != Order.Status.CONFIRMED) {
            throw new IllegalStateException("only a confirmed order can be placed, not a " + order.status() + " one");
        }
        List<String> log = new ArrayList<>();
        Deque<Compensation> compensations = new ArrayDeque<>();
        Result result;
        try {
            String reservation = step("reserve", log, () -> inventory.reserve(order.id(), order.lines()));
            compensations.push(new Compensation("release", () -> inventory.release(reservation)));
            String charge = step("charge", log, () -> payments.charge(order.id(), order.total()));
            compensations.push(new Compensation("refund", () -> payments.refund(charge)));
            step("ship", log, () -> shipping.ship(order.id()));
            order.markShipped();
            result = new Result(Outcome.COMPLETED, List.copyOf(log));
        } catch (SagaStepFailed failed) {
            boolean stuck = false;
            while (!compensations.isEmpty()) {
                Compensation c = compensations.pop();
                try {
                    step(c.name(), log, () -> {
                        c.action().run();
                        return null;
                    });
                } catch (SagaStepFailed compensationFailed) {
                    stuck = true;
                }
            }
            if (stuck) {
                deadLetters.add(order.id());
                result = new Result(Outcome.STUCK, List.copyOf(log));
            } else {
                order.cancel("saga: " + failed.step + " failed: " + failed.getMessage());
                result = new Result(Outcome.COMPENSATED, List.copyOf(log));
            }
        }
        results.put(order.id(), result);
        return result;
    }

    private static final class SagaStepFailed extends RuntimeException {
        final String step;

        SagaStepFailed(String step, String message) {
            super(message);
            this.step = step;
        }
    }

    private <T> T step(String name, List<String> log, Supplier<T> action) {
        for (int attempt = 1; ; attempt++) {
            try {
                T value = action.get();
                log.add(name + " ok");
                return value;
            } catch (StepFailed e) {
                if (e.retryable() && attempt < maxAttempts) {
                    log.add(name + " retry: " + e.getMessage());
                    continue;
                }
                log.add(name + " failed: " + e.getMessage());
                throw new SagaStepFailed(name, e.getMessage());
            }
        }
    }
}
