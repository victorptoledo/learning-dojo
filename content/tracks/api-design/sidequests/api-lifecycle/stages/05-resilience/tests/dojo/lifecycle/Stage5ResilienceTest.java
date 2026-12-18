package dojo.lifecycle;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.lifecycle.CircuitBreaker.State;
import dojo.lifecycle.LoadShedder.Priority;
import org.junit.jupiter.api.Test;

class Stage5ResilienceTest {

    private final CircuitBreaker breaker = new CircuitBreaker(10, 0.5, 4, 30, 2);

    @Test
    void itOpensWhenEnoughCallsFail() {
        breaker.record(false, 0);
        breaker.record(false, 1);
        breaker.record(false, 2);
        assertEquals(State.CLOSED, breaker.state(2));
        assertTrue(breaker.allow(2));
        breaker.record(true, 3);
        assertEquals(State.OPEN, breaker.state(3));
        assertFalse(breaker.allow(5));
    }

    @Test
    void aFewFailuresAreTolerated() {
        breaker.record(true, 0);
        breaker.record(true, 1);
        breaker.record(false, 2);
        breaker.record(true, 3);
        breaker.record(false, 4);
        assertEquals(State.CLOSED, breaker.state(4));
    }

    @Test
    void onlyTheLastCallsCount() {
        for (int i = 0; i < 10; i++) {
            breaker.record(true, i);
        }
        for (int i = 0; i < 4; i++) {
            breaker.record(false, 10 + i);
        }
        assertEquals(State.CLOSED, breaker.state(14));
        breaker.record(false, 15);
        assertEquals(State.OPEN, breaker.state(15));
    }

    private void trip() {
        for (int i = 0; i < 4; i++) {
            breaker.record(false, 0);
        }
    }

    @Test
    void afterTheWaitItLetsAFewTrialsThrough() {
        trip();
        assertFalse(breaker.allow(29));
        assertEquals(State.HALF_OPEN, breaker.state(30));
        assertTrue(breaker.allow(30));
        assertTrue(breaker.allow(30));
        assertFalse(breaker.allow(30));
    }

    @Test
    void successfulTrialsCloseIt() {
        trip();
        breaker.allow(30);
        breaker.allow(30);
        breaker.record(true, 31);
        assertEquals(State.HALF_OPEN, breaker.state(31));
        breaker.record(true, 32);
        assertEquals(State.CLOSED, breaker.state(32));
        breaker.record(false, 33);
        breaker.record(false, 34);
        breaker.record(false, 35);
        assertEquals(State.CLOSED, breaker.state(35));
    }

    @Test
    void aFailedTrialOpensItAgain() {
        trip();
        breaker.allow(30);
        breaker.record(false, 31);
        assertEquals(State.OPEN, breaker.state(31));
        assertFalse(breaker.allow(60));
        assertTrue(breaker.allow(61));
    }

    @Test
    void sheddingStartsWithTheLeastImportantWork() {
        LoadShedder shedder = new LoadShedder(10);
        assertEquals(5, shedder.limit(Priority.SHEDDABLE));
        assertEquals(9, shedder.limit(Priority.DEFAULT));
        assertEquals(10, shedder.limit(Priority.CRITICAL));
        for (int i = 0; i < 5; i++) {
            assertNull(shedder.admit(Priority.SHEDDABLE));
        }
        Response shed = shedder.admit(Priority.SHEDDABLE);
        assertEquals(503, shed.status());
        assertEquals("30", shed.headers().get("Retry-After"));
        assertEquals("{\"type\":\"about:blank\",\"title\":\"Service Unavailable\",\"status\":503,"
                + "\"detail\":\"Overloaded: sheddable requests are being shed\"}", shed.body());
        for (int i = 0; i < 4; i++) {
            assertNull(shedder.admit(Priority.DEFAULT));
        }
        assertEquals("5", shedder.admit(Priority.DEFAULT).headers().get("Retry-After"));
        assertNull(shedder.admit(Priority.CRITICAL));
        assertEquals(503, shedder.admit(Priority.CRITICAL).status());
        assertEquals(10, shedder.inFlight());
        shedder.release();
        assertNull(shedder.admit(Priority.CRITICAL));
    }

    @Test
    void releaseNeedsSomethingInFlight() {
        assertThrows(IllegalStateException.class, () -> new LoadShedder(2).release());
        assertThrows(IllegalArgumentException.class, () -> new LoadShedder(0));
    }
}
