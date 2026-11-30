package dojo.overload;

import static dojo.overload.TestClock.reason;
import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Duration;
import java.util.Map;
import org.junit.jupiter.api.Test;

class Stage3AdaptiveTest {

    private static final Duration FAST = Duration.ofMillis(40);
    private static final Duration SLOW = Duration.ofMillis(900);

    private final TestClock clock = new TestClock();
    private final AdmissionControl control = new AdmissionControl(clock, 40, Map.of("db", 40));

    private void served(int count, Duration latency, boolean ok) {
        for (int i = 0; i < count; i++) {
            control.enter("db", Priority.CRITICAL).record(latency, ok);
        }
    }

    @Test
    void theLimitStartsAtTheCapacity() {
        assertEquals(40, control.limit());
        served(100, FAST, true);
        assertEquals(40, control.limit(), "the limit never goes above the capacity");
    }

    @Test
    void aSlowRequestHalvesTheLimit() {
        served(1, SLOW, true);
        assertEquals(20, control.limit());
        served(1, Duration.ofMillis(250), true);
        clock.advance(Duration.ofSeconds(5));
        served(1, Duration.ofMillis(250), true);
        assertEquals(20, control.limit(), "exactly the target is not slow");
    }

    @Test
    void anErrorHalvesTheLimitToo() {
        served(1, FAST, false);
        assertEquals(20, control.limit());
    }

    @Test
    void aBurstOfBadNewsHalvesOncePerSecond() {
        served(10, SLOW, true);
        assertEquals(20, control.limit());
        clock.advance(Duration.ofMillis(999));
        served(1, SLOW, false);
        assertEquals(20, control.limit());
        clock.advance(Duration.ofMillis(1));
        served(1, SLOW, true);
        assertEquals(10, control.limit());
    }

    @Test
    void theLimitNeverDropsBelowOne() {
        for (int i = 0; i < 10; i++) {
            served(1, SLOW, false);
            clock.advance(Duration.ofSeconds(1));
        }
        assertEquals(1, control.limit());
        control.enter("db", Priority.CRITICAL);
    }

    @Test
    void aFullWindowOfGoodRequestsRaisesTheLimitByOne() {
        served(1, SLOW, true);
        assertEquals(20, control.limit());
        served(19, FAST, true);
        assertEquals(20, control.limit());
        served(1, FAST, true);
        assertEquals(21, control.limit());
        served(20, FAST, true);
        assertEquals(21, control.limit());
        served(1, FAST, true);
        assertEquals(22, control.limit());
    }

    @Test
    void aBadRequestStartsTheWindowAgain() {
        served(1, SLOW, true);
        served(15, FAST, true);
        served(1, SLOW, true); // inside the cooldown: the limit stays, the count restarts
        assertEquals(20, control.limit());
        served(19, FAST, true);
        assertEquals(20, control.limit());
        served(1, FAST, true);
        assertEquals(21, control.limit());
    }

    @Test
    void sheddingFollowsTheLimit() {
        served(1, SLOW, true);
        served(1, SLOW, true);
        clock.advance(Duration.ofSeconds(1));
        served(1, SLOW, true); // 40 -> 20 -> 10
        assertEquals(10, control.limit());
        for (int i = 0; i < 5; i++) {
            control.enter("db", Priority.NORMAL);
        }
        assertEquals("shed BATCH", reason(() -> control.enter("db", Priority.BATCH)));
        for (int i = 0; i < 3; i++) {
            control.enter("db", Priority.NORMAL);
        }
        assertEquals("shed NORMAL", reason(() -> control.enter("db", Priority.NORMAL)));
        control.enter("db", Priority.CRITICAL);
        control.enter("db", Priority.CRITICAL);
        assertEquals("at capacity", reason(() -> control.enter("db", Priority.CRITICAL)));
    }

    @Test
    void permitsAlreadyInsideStayWhenTheLimitDrops() {
        for (int i = 0; i < 30; i++) {
            control.enter("db", Priority.CRITICAL);
        }
        control.enter("db", Priority.CRITICAL).record(SLOW, false);
        assertEquals(20, control.limit());
        assertEquals(30, control.inFlight());
        assertEquals("at capacity", reason(() -> control.enter("db", Priority.CRITICAL)));
    }

    @Test
    void recordClosesThePermitOnceAndOnlyCountsOnce() {
        Permit permit = control.enter("db");
        permit.record(SLOW, false);
        assertEquals(0, control.inFlight());
        clock.advance(Duration.ofSeconds(1));
        permit.record(SLOW, false);
        permit.close();
        assertEquals(20, control.limit(), "a closed permit changed the limit");
        assertEquals(0, control.inFlight());

        Permit closed = control.enter("db");
        closed.close();
        clock.advance(Duration.ofSeconds(1));
        closed.record(SLOW, false);
        assertEquals(20, control.limit());
    }

    @Test
    void closeWithoutARecordLeavesTheLimitAlone() {
        served(1, SLOW, true);
        for (int i = 0; i < 50; i++) {
            control.enter("db").close();
        }
        assertEquals(20, control.limit());
    }
}
