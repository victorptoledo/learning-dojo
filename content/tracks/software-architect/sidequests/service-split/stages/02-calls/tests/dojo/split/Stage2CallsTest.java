package dojo.split;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class Stage2CallsTest {

    static final List<Call> CALLS = List.of(
            new Call("orders", "catalog", 3),
            new Call("orders", "customers", 1),
            new Call("orders", "payments", 1),
            new Call("payments", "orders", 1),
            new Call("inventory", "catalog", 2),
            new Call("reports", "orders", 5));

    @Test
    void inTheMonolithNothingCrossesTheNetwork() {
        assertEquals(new CallReport(0, List.of(), List.of()), Shop.split(Shop.monolith()).calls(CALLS, 3));
    }

    @Test
    void oneServicePerModuleMakesEveryCallRemote() {
        assertEquals(new CallReport(13, List.of(
                "inventory -> catalog x2",
                "orders -> catalog x3",
                "orders -> customers x1",
                "orders -> payments x1",
                "payments -> orders x1",
                "reports -> orders x5"), List.of("orders -> catalog", "reports -> orders")),
                Shop.split(Shop.byModule()).calls(CALLS, 3));
    }

    @Test
    void callsInsideAServiceAreFreeAndCallsBetweenTheSameServicesAddUp() {
        List<Call> calls = new ArrayList<>(CALLS);
        calls.add(new Call("payments", "inventory", 2));
        assertEquals(new CallReport(11, List.of(
                "checkout -> catalog x5",
                "checkout -> customers x1",
                "reports -> checkout x5"), List.of("checkout -> catalog", "reports -> checkout")),
                Shop.split(Shop.coarse()).calls(calls, 5));
    }

    @Test
    void aCallToAnUnknownModuleIsAMistake() {
        assertThrows(IllegalArgumentException.class,
                () -> Shop.split(Shop.coarse()).calls(List.of(new Call("orders", "billing", 1)), 3));
    }
}
