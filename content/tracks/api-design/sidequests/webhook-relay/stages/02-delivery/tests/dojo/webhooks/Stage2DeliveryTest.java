package dojo.webhooks;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class Stage2DeliveryTest {

    static final class ScriptedSender implements Sender {
        final Deque<Integer> statuses = new ArrayDeque<>();
        final List<Map<String, String>> headers = new ArrayList<>();
        final List<String> urls = new ArrayList<>();
        int otherwise = 200;

        ScriptedSender then(int... codes) {
            for (int code : codes) {
                statuses.add(code);
            }
            return this;
        }

        @Override
        public int post(String url, Map<String, String> h, String body) {
            urls.add(url);
            headers.add(h);
            int status = statuses.isEmpty() ? otherwise : statuses.poll();
            if (status == -1) {
                throw new UncheckedIOException(new IOException("connection reset"));
            }
            return status;
        }
    }

    private final ScriptedSender sender = new ScriptedSender();
    private final Dispatcher dispatcher = new Dispatcher(sender);
    private final Endpoint shop = new Endpoint("https://shop.example/hooks", "whsec_shop");
    private final Event paid = new Event("evt_1", "invoice.paid", "{\"invoice\":\"in_9\"}");

    private List<String> outcomes() {
        return dispatcher.attempts().stream().map(a -> a.at() + " #" + a.attempt() + " " + a.outcome()).toList();
    }

    @Test
    void aDeliveryIsSignedAndSentWhenDue() {
        dispatcher.enqueue(shop, paid, 1000);
        dispatcher.tick(999);
        assertEquals(List.of(), dispatcher.attempts());
        dispatcher.tick(1000);
        assertEquals(List.of("1000 #1 delivered"), outcomes());
        Map<String, String> h = sender.headers.get(0);
        assertEquals("application/json", h.get("Content-Type"));
        assertEquals("evt_1", h.get("Webhook-Id"));
        assertEquals(Signature.sign("whsec_shop", 1000, paid.body()), h.get("Webhook-Signature"));
        assertEquals(0, dispatcher.pending());
    }

    @Test
    void failuresAreRetriedOnTheSchedule() {
        sender.then(503, -1, 429);
        dispatcher.enqueue(shop, paid, 0);
        for (long t : new long[] {0, 59, 60, 360, 2159, 2160}) {
            dispatcher.tick(t);
        }
        assertEquals(List.of("0 #1 failed 503", "60 #2 network error", "360 #3 failed 429", "2160 #4 delivered"), outcomes());
        assertEquals(List.of(), dispatcher.deadLetters());
    }

    @Test
    void afterFiveAttemptsItIsDeadLettered() {
        sender.otherwise = 500;
        dispatcher.enqueue(shop, paid, 0);
        for (long t = 0; t <= 10_000; t += 30) {
            dispatcher.tick(t);
        }
        assertEquals(List.of("0 #1 failed 500", "60 #2 failed 500", "360 #3 failed 500", "2160 #4 failed 500", "9360 #5 failed 500"), outcomes());
        assertEquals(List.of("https://shop.example/hooks evt_1 exhausted"), dispatcher.deadLetters());
    }

    @ParameterizedTest
    @ValueSource(ints = {400, 401, 404, 422})
    void aClientErrorIsNotRetried(int status) {
        sender.then(status);
        dispatcher.enqueue(shop, paid, 0);
        dispatcher.tick(0);
        dispatcher.tick(100_000);
        assertEquals(1, dispatcher.attempts().size());
        assertEquals(List.of("https://shop.example/hooks evt_1 rejected " + status), dispatcher.deadLetters());
    }

    @Test
    void goneDisablesTheEndpointAtOnce() {
        sender.then(410);
        dispatcher.enqueue(shop, paid, 0);
        dispatcher.enqueue(shop, new Event("evt_2", "invoice.paid", "{}"), 0);
        dispatcher.tick(0);
        assertTrue(dispatcher.disabled(shop.url()));
        assertEquals(1, sender.urls.size());
        dispatcher.enqueue(shop, new Event("evt_3", "invoice.paid", "{}"), 5);
        assertEquals(List.of(
                "https://shop.example/hooks evt_1 gone",
                "https://shop.example/hooks evt_2 disabled",
                "https://shop.example/hooks evt_3 disabled"), dispatcher.deadLetters());
    }

    @Test
    void threeDeadEventsInARowDisableAnEndpoint() {
        Endpoint other = new Endpoint("https://other.example/in", "s");
        sender.then(400, 200, 400, 400);
        dispatcher.enqueue(shop, new Event("e1", "t", "{}"), 0);
        dispatcher.enqueue(other, new Event("e2", "t", "{}"), 0);
        dispatcher.enqueue(shop, new Event("e3", "t", "{}"), 0);
        dispatcher.tick(0);
        assertFalse(dispatcher.disabled(shop.url()));
        dispatcher.enqueue(shop, new Event("e5", "t", "{}"), 1);
        dispatcher.tick(1);
        assertTrue(dispatcher.disabled(shop.url()));
        assertFalse(dispatcher.disabled(other.url()));
    }

    @Test
    void aDeliveryResetsTheCount() {
        sender.then(400, 400, 200, 400, 400);
        for (int i = 1; i <= 5; i++) {
            dispatcher.enqueue(shop, new Event("e" + i, "t", "{}"), i);
            dispatcher.tick(i);
        }
        assertFalse(dispatcher.disabled(shop.url()));
    }

    @Test
    void dueDeliveriesGoInDueOrderThenQueueOrder() {
        Endpoint a = new Endpoint("https://a.example", "s");
        Endpoint b = new Endpoint("https://b.example", "s");
        dispatcher.enqueue(b, new Event("late", "t", "{}"), 20);
        dispatcher.enqueue(a, new Event("first", "t", "{}"), 10);
        dispatcher.enqueue(b, new Event("second", "t", "{}"), 10);
        dispatcher.tick(30);
        assertEquals(List.of("first", "second", "late"), dispatcher.attempts().stream().map(Attempt::eventId).toList());
    }
}
