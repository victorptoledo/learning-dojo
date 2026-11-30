package dojo.overload;

import static dojo.overload.TestClock.reason;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.api.Test;

class Stage1DeadlinesTest {

    private final TestClock clock = new TestClock();

    private static Duration ms(long millis) {
        return Duration.ofMillis(millis);
    }

    @Test
    void aDeadlineCountsDownWithTheClock() {
        Deadline deadline = Deadline.after(clock, ms(800));
        assertEquals(ms(800), deadline.remaining());
        clock.advanceMillis(300);
        assertEquals(ms(500), deadline.remaining());
        assertFalse(deadline.expired());
        clock.advanceMillis(500);
        assertEquals(Duration.ZERO, deadline.remaining());
        assertTrue(deadline.expired());
        clock.advanceMillis(100);
        assertEquals(Duration.ZERO, deadline.remaining(), "remaining is never negative");
    }

    @Test
    void aBudgetIsPositiveAndAtMostThirtySeconds() {
        assertEquals(Duration.ofSeconds(30), Deadline.after(clock, Duration.ofMinutes(5)).remaining());
        assertThrows(IllegalArgumentException.class, () -> Deadline.after(clock, Duration.ZERO));
        assertThrows(IllegalArgumentException.class, () -> Deadline.after(clock, ms(-1)));
        assertThrows(IllegalArgumentException.class, () -> Deadline.after(clock, null));
    }

    @ParameterizedTest(name = "header [{0}] gives {1} ms")
    @CsvSource(delimiter = '|', nullValues = "NULL", value = {
        "800|800",
        "' 1200 '|1200",
        "1|1",
        "30000|30000",
        "30001|30000",
        "999999999|30000",
        "99999999999999999999999|30000",
        "NULL|5000",
        "''|5000",
        "0|5000",
        "-5|5000",
        "+5|5000",
        "1.5|5000",
        "800ms|5000",
        "abc|5000",
        "١٢٣|5000",
    })
    void theHeaderIsMillisecondsOrTheDefault(String header, long expected) {
        assertEquals(ms(expected), Deadline.fromHeader(clock, header).remaining());
    }

    @Test
    void aCallGetsItsOwnTimeoutWhenTheBudgetIsLarge() {
        Deadline deadline = Deadline.after(clock, ms(800));
        assertEquals(ms(300), deadline.forCall(ms(300)));
    }

    @Test
    void aCallGetsWhatIsLeftMinusTheMarginWhenTheBudgetIsShort() {
        Deadline deadline = Deadline.after(clock, ms(800));
        clock.advanceMillis(600);
        assertEquals(ms(180), deadline.forCall(ms(300)));
        clock.advanceMillis(170);
        assertEquals(ms(10), deadline.forCall(ms(300)));
    }

    @Test
    void aCallThatCannotGetTenMillisecondsIsNotMade() {
        Deadline deadline = Deadline.after(clock, ms(800));
        clock.advanceMillis(771);
        assertEquals("deadline exceeded", reason(() -> deadline.forCall(ms(300))));
        assertEquals("deadline exceeded", reason(() -> Deadline.after(clock, ms(500)).forCall(ms(5))));
    }

    @Test
    void theHeaderSentDownstreamIsWhatIsLeft() {
        Deadline deadline = Deadline.fromHeader(clock, "800");
        clock.advance(Duration.ofNanos(250_400_000));
        assertEquals("549", deadline.toHeader(), "whole milliseconds, rounded down");
        clock.advanceMillis(549);
        assertEquals("deadline exceeded", reason(deadline::toHeader));
    }
}
