package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.Callable;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;

@Timeout(8)
class JobRunnerGradingTest {
    private static final Duration SHORT = Duration.ofMillis(10);

    private static Optional<Duration> millis(long n) {
        return Optional.of(Duration.ofMillis(n));
    }

    /** Fails this many times, then returns "ok". */
    private static Callable<String> failing(int times) {
        var calls = new AtomicInteger();
        return () -> {
            int call = calls.incrementAndGet();
            if (call <= times) {
                throw new IllegalStateException("jam " + call);
            }
            return "ok";
        };
    }

    @Test
    void policies() {
        assertEquals(Optional.empty(), RetryPolicy.never().delayAfter(1));
        var fixed = RetryPolicy.fixed(2, SHORT);
        assertEquals(List.of(millis(10), millis(10), Optional.empty()),
                List.of(fixed.delayAfter(1), fixed.delayAfter(2), fixed.delayAfter(3)));
        var doubling = RetryPolicy.doubling(3, SHORT);
        assertEquals(List.of(millis(10), millis(20), millis(40), Optional.empty()),
                List.of(doubling.delayAfter(1), doubling.delayAfter(2), doubling.delayAfter(3), doubling.delayAfter(4)));
    }

    @Test
    void impossible_settings_are_refused() {
        assertThrows(IllegalArgumentException.class, () -> RetryPolicy.fixed(-1, SHORT));
        assertThrows(IllegalArgumentException.class, () -> RetryPolicy.doubling(-1, SHORT));
        assertThrows(IllegalArgumentException.class, () -> new JobRunner(RetryPolicy.never(), 0));
    }

    @Test
    void retries_until_it_works_or_gives_up() throws Exception {
        var runner = new JobRunner(RetryPolicy.fixed(2, SHORT), 5);
        assertEquals(List.of(new Outcome.Done<>("ok", 3), new Outcome.GaveUp<String>("jam 3", 3),
                new Outcome.Done<>("ok", 1)), runner.runAll(List.of(failing(2), failing(3), failing(0))));
        assertEquals(7, runner.attempts());
    }

    @Test
    void only_a_few_attempts_run_at_once() throws Exception {
        var runner = new JobRunner(RetryPolicy.never(), 4);
        var now = new AtomicInteger();
        var most = new AtomicInteger();
        Callable<Integer> job = () -> {
            most.accumulateAndGet(now.incrementAndGet(), Math::max);
            Thread.sleep(40);
            return now.decrementAndGet();
        };
        assertEquals(20, runner.runAll(Collections.nCopies(20, job)).size());
        assertEquals(4, most.get());
    }

    @Test
    void a_failed_attempt_gives_its_permit_back() throws Exception {
        var runner = new JobRunner(RetryPolicy.never(), 1);
        for (int i = 0; i < 3; i++) {
            assertEquals(List.of(new Outcome.GaveUp<String>("jam 1", 1)), runner.runAll(List.of(failing(1))));
        }
    }

    @Test
    void a_waiting_job_holds_no_permit() throws Exception {
        var runner = new JobRunner(RetryPolicy.fixed(1, Duration.ofMillis(400)), 1);
        long start = System.nanoTime();
        List<Callable<String>> jobs = new ArrayList<>();
        for (int i = 0; i < 5; i++) {
            jobs.add(failing(1));
        }
        assertEquals(Collections.nCopies(5, new Outcome.Done<>("ok", 2)), runner.runAll(jobs));
        long took = (System.nanoTime() - start) / 1_000_000;
        assertTrue(took >= 390 && took < 1500, "took " + took + " ms: the jobs must wait at the same time");
    }

    @Test
    void jobs_run_on_virtual_threads() throws Exception {
        var virtual = new AtomicBoolean();
        new JobRunner(RetryPolicy.never(), 1).runAll(List.of(() -> {
            virtual.set(Thread.currentThread().isVirtual());
            return 0;
        }));
        assertTrue(virtual.get());
    }

    @Test
    void no_attempt_is_lost_in_the_count() throws Exception {
        var runner = new JobRunner(RetryPolicy.fixed(4, Duration.ZERO), 64);
        List<Callable<String>> jobs = new ArrayList<>();
        for (int i = 0; i < 4000; i++) {
            jobs.add(failing(4));
        }
        runner.runAll(jobs);
        assertEquals(20_000, runner.attempts());
    }
}
