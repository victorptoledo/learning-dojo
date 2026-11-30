package dojo.split;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class Stage3FlowsTest {

    static final Flow CHECKOUT = new Flow("checkout", "orders", List.of(
            new Flow.Step("orders", "customers", 4),
            new Flow.Step("orders", "catalog", 6),
            new Flow.Step("orders", "payments", 30)));

    static Map<String, Double> availability() {
        Map<String, Double> up = new HashMap<>();
        for (String service : List.of("shop", "catalog", "inventory", "orders", "payments", "customers", "checkout")) {
            up.put(service, 0.999);
        }
        up.put("reports", 0.99);
        return up;
    }

    @Test
    void inTheMonolithAFlowCostsOnlyItsWork() {
        assertEquals(new FlowReport("checkout", 40, 0, List.of("shop"), 0.999),
                Shop.split(Shop.monolith()).flow(CHECKOUT, availability()));
    }

    @Test
    void everyRemoteCallAddsARoundTripAndEveryServiceItsDowntime() {
        assertEquals(new FlowReport("checkout", 70, 3, List.of("catalog", "customers", "orders", "payments"), 0.996006),
                Shop.split(Shop.byModule()).flow(CHECKOUT, availability()));
    }

    @Test
    void aCoarserSplitHasFewerHops() {
        assertEquals(new FlowReport("checkout", 60, 2, List.of("catalog", "checkout", "customers"), 0.997003),
                Shop.split(Shop.coarse()).flow(CHECKOUT, availability()));
    }

    @Test
    void aFlowWithoutCallsNeedsOnlyItsEntryService() {
        Flow browse = new Flow("browse", "reports", List.of());
        assertEquals(new FlowReport("browse", 0, 0, List.of("reports"), 0.99),
                Shop.split(Shop.byModule()).flow(browse, availability()));
    }

    @Test
    void aServiceWithoutAvailabilityIsAMistake() {
        Map<String, Double> up = availability();
        up.remove("payments");
        IllegalArgumentException error = assertThrows(IllegalArgumentException.class,
                () -> Shop.split(Shop.byModule()).flow(CHECKOUT, up));
        assertEquals("no availability for payments", error.getMessage());
    }
}
