package dojo.webhooks;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.webhooks.Receiver.Outcome;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Random;
import org.junit.jupiter.api.Test;

class Stage4ReceiverTest {

    private static Delivery d(String id, String resource, long version, String body) {
        return new Delivery(id, resource, version, body);
    }

    @Test
    void changesAreApplied() {
        Receiver r = new Receiver(100);
        assertEquals(Outcome.APPLIED, r.receive(d("e1", "order/1", 1, "created")));
        assertEquals(Outcome.APPLIED, r.receive(d("e2", "order/1", 2, "paid")));
        assertEquals(Outcome.APPLIED, r.receive(d("e3", "order/2", 1, "created")));
        assertEquals(Map.of("order/1", "paid", "order/2", "created"), r.state());
    }

    @Test
    void aRedeliveryIsADuplicate() {
        Receiver r = new Receiver(100);
        r.receive(d("e1", "order/1", 1, "created"));
        assertEquals(Outcome.DUPLICATE, r.receive(d("e1", "order/1", 1, "created")));
    }

    @Test
    void anOlderVersionNeverOverwritesANewerOne() {
        Receiver r = new Receiver(100);
        r.receive(d("e2", "order/1", 2, "paid"));
        assertEquals(Outcome.STALE, r.receive(d("e1", "order/1", 1, "created")));
        assertEquals(Outcome.STALE, r.receive(d("e9", "order/1", 2, "paid again")));
        assertEquals(Map.of("order/1", "paid"), r.state());
    }

    @Test
    void forgottenIdsAreStillCaughtByTheVersion() {
        Receiver r = new Receiver(2);
        r.receive(d("e1", "order/1", 1, "created"));
        r.receive(d("e2", "order/2", 1, "created"));
        r.receive(d("e3", "order/3", 1, "created"));
        assertEquals(Outcome.STALE, r.receive(d("e1", "order/1", 1, "created")));
        assertEquals(Outcome.DUPLICATE, r.receive(d("e3", "order/3", 1, "created")));
        assertThrows(IllegalArgumentException.class, () -> new Receiver(0));
    }

    @Test
    void anyOrderWithRepeatsEndsInTheSameState() {
        List<Delivery> deliveries = new ArrayList<>();
        for (int resource = 1; resource <= 5; resource++) {
            for (int version = 1; version <= 4; version++) {
                Delivery delivery = d("e" + resource + "-" + version, "order/" + resource, version, "v" + version);
                deliveries.add(delivery);
                deliveries.add(delivery);
            }
        }
        Collections.shuffle(deliveries, new Random(7));
        Receiver r = new Receiver(1000);
        deliveries.forEach(r::receive);
        assertEquals(Map.of("order/1", "v4", "order/2", "v4", "order/3", "v4", "order/4", "v4", "order/5", "v4"), r.state());
    }
}
