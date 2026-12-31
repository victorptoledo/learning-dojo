package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import java.util.Map;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.function.BooleanSupplier;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;
import org.springframework.boot.health.contributor.Status;
import org.springframework.boot.test.context.runner.ApplicationContextRunner;

@Timeout(30)
class WorkerGradingTest {
    /** Remembers what it printed, fails on "bad" and waits on "slow". */
    static class TestPrinter extends Printer {
        final List<String> printed = new CopyOnWriteArrayList<>();
        final CountDownLatch busy = new CountDownLatch(1);
        volatile boolean interrupted;

        @Override
        public void print(String letter) {
            if (letter.startsWith("bad")) {
                throw new IllegalStateException("no ink for " + letter);
            }
            if (letter.equals("slow")) {
                busy.countDown();
                try {
                    Thread.sleep(700);
                } catch (InterruptedException e) {
                    interrupted = true;
                    return;
                }
            }
            printed.add(letter);
        }
    }

    final Outbox outbox = new Outbox();
    final TestPrinter printer = new TestPrinter();
    final LetterWorker worker = new LetterWorker(outbox, printer);
    final LetterHealth health = new LetterHealth(worker, outbox);

    @AfterEach
    void end() {
        worker.stop();
    }

    static void until(String what, BooleanSupplier condition) throws InterruptedException {
        long end = System.nanoTime() + TimeUnit.SECONDS.toNanos(5);
        while (!condition.getAsBoolean()) {
            assertTrue(System.nanoTime() < end, "never happened: " + what);
            Thread.sleep(10);
        }
    }

    static long threads() {
        return Thread.getAllStackTraces().keySet().stream().filter(t -> t.getName().equals("letter-worker")).count();
    }

    @Test
    void letters_are_printed_in_order_by_one_thread() throws Exception {
        worker.start();
        worker.start();
        until("the thread letter-worker", () -> threads() > 0);
        assertEquals(1, threads());
        List.of("a", "b", "c").forEach(outbox::add);
        until("three letters", () -> printer.printed.size() == 3);
        assertEquals(List.of("a", "b", "c"), printer.printed);
    }

    @Test
    void stop_finishes_the_current_letter_and_keeps_the_others() throws Exception {
        worker.start();
        outbox.add("slow");
        outbox.add("next");
        assertTrue(printer.busy.await(5, TimeUnit.SECONDS));
        worker.stop();
        assertEquals(List.of("slow"), printer.printed, "stop() did not wait for the letter");
        assertFalse(printer.interrupted);
        assertFalse(worker.isRunning());
        assertEquals(0, threads());
        assertEquals(1, outbox.size());
    }

    @Test
    void a_stopped_worker_can_start_again() throws Exception {
        worker.stop();
        assertFalse(worker.isRunning());
        worker.start();
        worker.stop();
        outbox.add("later");
        worker.start();
        until("the letter after the second start", () -> printer.printed.contains("later"));
    }

    @Test
    void a_letter_that_fails_does_not_end_the_worker() throws Exception {
        worker.start();
        assertNull(worker.lastError());
        outbox.add("bad 1");
        until("the error", () -> "no ink for bad 1".equals(worker.lastError()));
        outbox.add("good");
        until("the next letter", () -> printer.printed.contains("good"));
        until("no error any more", () -> worker.lastError() == null);
    }

    @Test
    void the_health_tells_what_is_wrong() throws Exception {
        assertEquals(Status.DOWN, health.health().getStatus());
        assertEquals(Map.of("error", "stopped", "waiting", 0), health.health().getDetails());
        worker.start();
        assertEquals(Status.UP, health.health().getStatus());
        assertEquals(Map.of("waiting", 0), health.health().getDetails());
        outbox.add("bad 2");
        until("DOWN", () -> health.health().getStatus().equals(Status.DOWN));
        assertEquals(Map.of("error", "no ink for bad 2", "waiting", 0), health.health().getDetails());
        worker.stop();
        outbox.add("x");
        assertEquals(Map.of("error", "stopped", "waiting", 1), health.health().getDetails());
    }

    @Test
    void spring_starts_and_stops_it() {
        LetterWorker[] seen = new LetterWorker[1];
        new ApplicationContextRunner().withUserConfiguration(Outbox.class, Printer.class, LetterWorker.class).run(context -> {
            seen[0] = context.getBean(LetterWorker.class);
            assertTrue(seen[0].isRunning());
        });
        assertFalse(seen[0].isRunning());
    }
}
