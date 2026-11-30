package dojo.overload;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import org.junit.jupiter.api.Test;

class Stage4RetryBudgetTest {

    private final TestClock clock = new TestClock();
    private final RetryBudget budget = new RetryBudget(clock);

    private void requests(int count) {
        for (int i = 0; i < count; i++) {
            budget.request();
        }
    }

    private int retriesAllowed() {
        int allowed = 0;
        while (budget.tryRetry()) {
            allowed++;
            if (allowed > 10_000) {
                throw new AssertionError("the budget never ran out");
            }
        }
        return allowed;
    }

    @Test
    void aQuietServiceMayStillRetryThreeTimes() {
        assertEquals(3, retriesAllowed());
        requests(5);
        assertFalse(budget.tryRetry());
    }

    @Test
    void retriesAreAtMostTenPercentOfTheRequests() {
        requests(100);
        assertEquals(10, retriesAllowed());
    }

    @Test
    void theMinimumIsAFloorNotABonus() {
        requests(50);
        assertEquals(5, retriesAllowed(), "5 is 10% of 50; the 3 are already inside it");
    }

    @Test
    void moreTrafficEarnsMoreRetries() {
        requests(100);
        assertEquals(10, retriesAllowed());
        requests(9);
        assertFalse(budget.tryRetry());
        requests(1);
        assertTrue(budget.tryRetry());
        assertFalse(budget.tryRetry(), "a refused retry must not count, and an allowed one must");
    }

    @Test
    void theWindowSlides() {
        requests(100);
        clock.advance(Duration.ofSeconds(5));
        assertEquals(10, retriesAllowed());
        clock.advance(Duration.ofSeconds(5));
        // the 100 requests left the window; the 10 retries are 5 seconds old and still count
        assertFalse(budget.tryRetry());
        clock.advance(Duration.ofSeconds(5));
        assertEquals(3, retriesAllowed());
    }

    @Test
    void justUnderTenSecondsStillCounts() {
        requests(100);
        clock.advance(Duration.ofSeconds(10).minusMillis(1));
        assertEquals(10, retriesAllowed());
    }

    @Test
    void aRetryThatTheDeadlineCannotFitIsRefusedWithoutSpendingTheBudget() {
        Deadline deadline = Deadline.after(clock, Duration.ofMillis(800));
        clock.advance(Duration.ofMillis(775));
        assertFalse(budget.tryRetry(deadline, Duration.ofMillis(300)));
        assertEquals(3, retriesAllowed());
    }

    @Test
    void aRetryThatFitsTheDeadlineSpendsTheBudget() {
        Deadline deadline = Deadline.after(clock, Duration.ofMillis(800));
        assertTrue(budget.tryRetry(deadline, Duration.ofMillis(300)));
        assertTrue(budget.tryRetry(deadline, Duration.ofMillis(300)));
        assertTrue(budget.tryRetry(deadline, Duration.ofMillis(300)));
        assertFalse(budget.tryRetry(deadline, Duration.ofMillis(300)));
    }
}
