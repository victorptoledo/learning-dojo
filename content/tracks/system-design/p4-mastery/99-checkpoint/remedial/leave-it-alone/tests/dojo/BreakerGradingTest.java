package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import dojo.Breaker.State;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CountDownLatch;
import org.junit.jupiter.api.Test;

class BreakerGradingTest {
    static class MovingClock extends Clock {
        volatile Instant now = Instant.parse("2030-01-01T00:00:00Z");

        @Override
        public Instant instant() {
            return now;
        }

        @Override
        public ZoneId getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(ZoneId zone) {
            return this;
        }
    }

    final MovingClock clock = new MovingClock();
    final Breaker breaker = new Breaker(4, 0.5, Duration.ofSeconds(30), clock);

    /** + works and - fails. Returns what the calls answered: o for ok, f for the fallback. */
    String calls(String results) {
        StringBuilder answers = new StringBuilder();
        for (char result : results.toCharArray()) {
            answers.append(breaker.call(() -> {
                if (result == '-') {
                    throw new IllegalStateException("ill");
                }
                return "o";
            }, () -> "f"));
        }
        return answers.toString();
    }

    void pass(int seconds) {
        clock.now = clock.now.plusSeconds(seconds);
    }

    @Test
    void it_looks_at_the_last_calls_only() {
        assertEquals("ff", calls("--"));
        assertEquals(State.CLOSED, breaker.state(), "two results are not enough to judge");
        assertEquals("oo", calls("++"));
        assertEquals(State.OPEN, breaker.state(), "two of the last four failed");
    }

    @Test
    void old_failures_are_forgotten() {
        calls("-+++");
        assertEquals("fooof", calls("-+++-"));
        assertEquals(State.CLOSED, breaker.state());
        assertEquals("f", calls("-"));
        assertEquals(State.OPEN, breaker.state());
    }

    @Test
    void open_and_the_way_back() {
        calls("----");
        assertEquals("fff", calls("+++"));
        pass(29);
        assertEquals("f", calls("+"));
        assertEquals(State.OPEN, breaker.state());
        pass(1);
        assertEquals(State.HALF_OPEN, breaker.state());
        assertEquals("oo", calls("++"));
        assertEquals(State.CLOSED, breaker.state());
        calls("-");
        assertEquals(State.CLOSED, breaker.state(), "the old failures still count");
    }

    @Test
    void a_failed_trial_starts_a_new_rest() {
        calls("----");
        pass(30);
        assertEquals("ff", calls("-+"));
        assertEquals(State.OPEN, breaker.state());
        pass(29);
        assertEquals("f", calls("+"));
        pass(1);
        assertEquals("o", calls("+"));
    }

    @Test
    void a_mistake_of_the_caller_is_no_illness() {
        for (int i = 0; i < 10; i++) {
            assertThrows(IllegalArgumentException.class, () -> breaker.call(() -> {
                throw new IllegalArgumentException("no such card");
            }, () -> "f"));
        }
        assertEquals(State.CLOSED, breaker.state());
        calls("--");
        assertEquals(State.OPEN, breaker.state());
        pass(30);
        assertThrows(IllegalArgumentException.class, () -> breaker.call(() -> {
            throw new IllegalArgumentException("no such card");
        }, () -> "f"));
        assertEquals(State.CLOSED, breaker.state(), "the service answered, so it is well");
    }

    @Test
    void only_one_trial_and_nobody_waits() {
        calls("----");
        pass(30);
        CountDownLatch started = new CountDownLatch(1);
        CountDownLatch finish = new CountDownLatch(1);
        var trial = CompletableFuture.supplyAsync(() -> breaker.call(() -> {
            started.countDown();
            await(finish);
            return "trial";
        }, () -> "f"));
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> {
            await(started);
            assertEquals("ff", calls("++"));
            finish.countDown();
            assertEquals("trial", trial.get());
        });
        assertEquals(State.CLOSED, breaker.state());
    }

    @Test
    void a_late_result_does_not_close_it() {
        CountDownLatch started = new CountDownLatch(1);
        CountDownLatch finish = new CountDownLatch(1);
        var slow = CompletableFuture.supplyAsync(() -> breaker.call(() -> {
            started.countDown();
            await(finish);
            return "late";
        }, () -> "f"));
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> {
            await(started);
            calls("----");
            finish.countDown();
            assertEquals("late", slow.get());
        });
        assertEquals(State.OPEN, breaker.state());
    }

    static void await(CountDownLatch latch) {
        try {
            latch.await();
        } catch (InterruptedException e) {
            throw new IllegalStateException(e);
        }
    }
}
