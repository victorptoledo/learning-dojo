package dojo.overload;

import static dojo.overload.TestClock.reason;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.Test;

class Stage2AdmissionTest {

    private final TestClock clock = new TestClock();
    private final AdmissionControl control = new AdmissionControl(clock, 10,
            Map.of("payments", 3, "search", 8, "reports", 10));

    private List<Permit> fill(String dependency, Priority priority, int count) {
        List<Permit> permits = new ArrayList<>();
        for (int i = 0; i < count; i++) {
            permits.add(control.enter(dependency, priority));
        }
        return permits;
    }

    @Test
    void aPermitHoldsAPlaceUntilItIsClosed() {
        Permit first = control.enter("payments");
        Permit second = control.enter("search");
        assertEquals(2, control.inFlight());
        assertEquals(1, control.inFlight("payments"));
        first.close();
        first.close();
        assertEquals(1, control.inFlight(), "closing twice gave the place back twice");
        assertEquals(0, control.inFlight("payments"));
        try (Permit third = control.enter("payments")) {
            assertEquals(2, control.inFlight());
        }
        second.close();
        assertEquals(0, control.inFlight());
    }

    @Test
    void aFullBulkheadRefusesOnlyItsDependency() {
        fill("payments", Priority.CRITICAL, 3);
        assertEquals("bulkhead full: payments", reason(() -> control.enter("payments", Priority.CRITICAL)));
        control.enter("search");
        assertEquals(4, control.inFlight());
        assertEquals(3, control.inFlight("payments"), "a refused permit took a place");
    }

    @Test
    void batchWorkIsShedFromHalfTheCapacity() {
        fill("reports", Priority.BATCH, 4);
        control.enter("reports", Priority.BATCH);
        assertEquals("shed BATCH", reason(() -> control.enter("reports", Priority.BATCH)));
        assertEquals(5, control.inFlight());
    }

    @Test
    void normalWorkIsShedFromEightyPercent() {
        fill("search", Priority.NORMAL, 8);
        assertEquals("shed NORMAL", reason(() -> control.enter("search")));
        assertEquals("shed BATCH", reason(() -> control.enter("reports", Priority.BATCH)));
        control.enter("reports", Priority.CRITICAL);
    }

    @Test
    void criticalWorkIsRefusedOnlyWhenFull() {
        List<Permit> permits = fill("search", Priority.CRITICAL, 8);
        fill("reports", Priority.CRITICAL, 2);
        assertEquals("at capacity", reason(() -> control.enter("payments", Priority.CRITICAL)));
        permits.getFirst().close();
        control.enter("payments", Priority.CRITICAL);
    }

    @Test
    void sheddingIsDecidedBeforeTheBulkhead() {
        fill("payments", Priority.CRITICAL, 3);
        fill("search", Priority.NORMAL, 5);
        assertEquals("shed NORMAL", reason(() -> control.enter("payments")));
        assertEquals("bulkhead full: payments", reason(() -> control.enter("payments", Priority.CRITICAL)));
    }

    @Test
    void closingMakesRoomAgain() {
        List<Permit> permits = fill("reports", Priority.BATCH, 5);
        permits.get(2).close();
        control.enter("reports", Priority.BATCH);
        assertEquals(5, control.inFlight());
    }

    @Test
    void badSettingsAndUnknownDependenciesAreBugs() {
        assertThrows(IllegalArgumentException.class, () -> control.enter("email"));
        assertThrows(IllegalArgumentException.class, () -> new AdmissionControl(clock, 0, Map.of("a", 1)));
        assertThrows(IllegalArgumentException.class, () -> new AdmissionControl(clock, 5, Map.of("a", 0)));
        assertEquals(0, control.inFlight());
    }

    @Test
    void manyThreadsNeverPassTheLimits() throws Exception {
        AdmissionControl shared = new AdmissionControl(clock, 1_000, Map.of("db", 4));
        ExecutorService threads = Executors.newFixedThreadPool(8);
        try {
            List<Future<Integer>> results = new ArrayList<>();
            for (int t = 0; t < 8; t++) {
                results.add(threads.submit(() -> {
                    int worst = 0;
                    for (int i = 0; i < 20_000; i++) {
                        try (Permit permit = shared.enter("db", Priority.CRITICAL)) {
                            worst = Math.max(worst, shared.inFlight("db"));
                        } catch (Rejected busy) {
                            // the bulkhead was full: fine
                        }
                    }
                    return worst;
                }));
            }
            for (Future<Integer> result : results) {
                int worst = result.get(30, TimeUnit.SECONDS);
                assertEquals(true, worst <= 4, "the bulkhead let " + worst + " in");
            }
        } finally {
            threads.shutdownNow();
        }
        assertEquals(0, shared.inFlight());
        assertEquals(0, shared.inFlight("db"));
    }
}
