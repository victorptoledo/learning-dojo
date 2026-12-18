package dojo.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.orders.PlaceOrderSaga.Outcome;
import dojo.orders.PlaceOrderSaga.Result;
import dojo.orders.Services.StepFailed;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import org.junit.jupiter.api.Test;

class Stage4SagaTest {

    /** A fake of all three services: each call takes the next scripted failure for that step, if any. */
    static final class Fakes implements Services.Inventory, Services.Payments, Services.Shipping {
        final List<String> calls = new ArrayList<>();
        final java.util.Map<String, Deque<StepFailed>> failures = new java.util.HashMap<>();

        Fakes fail(String step, StepFailed... errors) {
            failures.computeIfAbsent(step, k -> new ArrayDeque<>()).addAll(List.of(errors));
            return this;
        }

        private void call(String step, String detail) {
            calls.add(step + " " + detail);
            Deque<StepFailed> queue = failures.get(step);
            if (queue != null && !queue.isEmpty()) {
                throw queue.poll();
            }
        }

        @Override
        public String reserve(String orderId, List<Line> lines) {
            call("reserve", orderId + " " + lines.size());
            return "R-" + orderId;
        }

        @Override
        public void release(String reservationId) {
            call("release", reservationId);
        }

        @Override
        public String charge(String orderId, Money amount) {
            call("charge", orderId + " " + amount.cents());
            return "C-" + orderId;
        }

        @Override
        public void refund(String chargeId) {
            call("refund", chargeId);
        }

        @Override
        public String ship(String orderId) {
            call("ship", orderId);
            return "S-" + orderId;
        }
    }

    static StepFailed timeout() {
        return new StepFailed("timeout", true);
    }

    static StepFailed declined() {
        return new StepFailed("card declined", false);
    }

    static Order confirmed(String id) {
        Order order = Order.place(id, "ana");
        order.addLine("book", 2, new Money(1500, "EUR"));
        order.confirm();
        return order;
    }

    @Test
    void theHappyPath() {
        Fakes f = new Fakes();
        Order order = confirmed("o-1");
        Result r = new PlaceOrderSaga(f, f, f, 3).run(order);
        assertEquals(new Result(Outcome.COMPLETED, List.of("reserve ok", "charge ok", "ship ok")), r);
        assertEquals(List.of("reserve o-1 1", "charge o-1 3000", "ship o-1"), f.calls);
        assertEquals(Order.Status.SHIPPED, order.status());
    }

    @Test
    void transientFailuresAreRetried() {
        Fakes f = new Fakes().fail("charge", timeout(), timeout());
        Result r = new PlaceOrderSaga(f, f, f, 3).run(confirmed("o-1"));
        assertEquals(List.of("reserve ok", "charge retry: timeout", "charge retry: timeout", "charge ok", "ship ok"), r.log());
        assertEquals(Outcome.COMPLETED, r.outcome());
    }

    @Test
    void aFailureCompensatesWhatWasDoneInReverse() {
        Fakes f = new Fakes().fail("ship", new StepFailed("no courier", false));
        Order order = confirmed("o-1");
        Result r = new PlaceOrderSaga(f, f, f, 3).run(order);
        assertEquals(new Result(Outcome.COMPENSATED,
                List.of("reserve ok", "charge ok", "ship failed: no courier", "refund ok", "release ok")), r);
        assertEquals(List.of("reserve o-1 1", "charge o-1 3000", "ship o-1", "refund C-o-1", "release R-o-1"), f.calls);
        assertEquals(Order.Status.CANCELLED, order.status());
        List<OrderEvent> events = order.pullEvents();
        assertEquals(new OrderEvent.OrderCancelled("o-1", "saga: ship failed: no courier"), events.get(events.size() - 1));
    }

    @Test
    void onlyCompletedStepsAreCompensated() {
        Fakes f = new Fakes().fail("charge", declined());
        Result r = new PlaceOrderSaga(f, f, f, 3).run(confirmed("o-1"));
        assertEquals(List.of("reserve ok", "charge failed: card declined", "release ok"), r.log());
        Fakes g = new Fakes().fail("reserve", timeout(), timeout());
        Result s = new PlaceOrderSaga(g, g, g, 2).run(confirmed("o-2"));
        assertEquals(new Result(Outcome.COMPENSATED, List.of("reserve retry: timeout", "reserve failed: timeout")), s);
    }

    @Test
    void aCompensationThatKeepsFailingGoesToTheDeadLetters() {
        Fakes f = new Fakes().fail("ship", declined()).fail("refund", timeout(), timeout(), timeout());
        PlaceOrderSaga saga = new PlaceOrderSaga(f, f, f, 3);
        Order order = confirmed("o-1");
        Result r = saga.run(order);
        assertEquals(new Result(Outcome.STUCK, List.of("reserve ok", "charge ok", "ship failed: card declined",
                "refund retry: timeout", "refund retry: timeout", "refund failed: timeout", "release ok")), r);
        assertEquals(List.of("o-1"), saga.deadLetters());
        assertEquals(Order.Status.CONFIRMED, order.status());
    }

    @Test
    void runningTwiceDoesNotRepeatTheSteps() {
        Fakes f = new Fakes();
        PlaceOrderSaga saga = new PlaceOrderSaga(f, f, f, 3);
        Order order = confirmed("o-1");
        Result first = saga.run(order);
        Result second = saga.run(order);
        assertEquals(first, second);
        assertEquals(3, f.calls.size());
    }

    @Test
    void onlyConfirmedOrdersArePlaced() {
        Fakes f = new Fakes();
        PlaceOrderSaga saga = new PlaceOrderSaga(f, f, f, 3);
        Order draft = Order.place("o-9", "ana");
        assertThrows(IllegalStateException.class, () -> saga.run(draft));
        assertThrows(IllegalArgumentException.class, () -> new PlaceOrderSaga(f, f, f, 0));
        assertEquals(List.of(), f.calls);
    }
}
