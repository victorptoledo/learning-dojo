package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Supplier;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;

@Timeout(value = 20, threadMode = Timeout.ThreadMode.SEPARATE_THREAD)
class SingleFlightGradingTest {
    final ExecutorService threads = Executors.newCachedThreadPool();
    final SingleFlight<String, Object> flights = new SingleFlight<>();
    final AtomicInteger worked = new AtomicInteger();
    final CountDownLatch started = new CountDownLatch(1);
    final CountDownLatch finish = new CountDownLatch(1);

    @AfterEach
    void stop() {
        finish.countDown();
        threads.shutdownNow();
    }

    /** Work that ends when the test says so. */
    Supplier<Object> slow(Supplier<Object> result) {
        return () -> {
            worked.incrementAndGet();
            started.countDown();
            try {
                finish.await();
            } catch (InterruptedException e) {
                throw new IllegalStateException(e);
            }
            return result.get();
        };
    }

    List<Future<Object>> tenCalls(Supplier<Object> result) throws InterruptedException {
        List<Future<Object>> calls = new ArrayList<>();
        Callable<Object> call = () -> flights.run("k", slow(result));
        calls.add(threads.submit(call));
        started.await();
        for (int i = 0; i < 9; i++) {
            calls.add(threads.submit(call));
        }
        while (flights.joined() < 9) {
            TimeUnit.MILLISECONDS.sleep(2);
        }
        return calls;
    }

    @Test
    void ten_calls_and_one_worker() throws Exception {
        Object result = new Object();
        var calls = tenCalls(() -> result);
        finish.countDown();
        for (var call : calls) {
            assertSame(result, call.get());
        }
        assertEquals(1, worked.get());
        assertEquals(9, flights.joined());
        assertEquals("new", flights.run("k", () -> "new"));
    }

    @Test
    void null_is_a_result() throws Exception {
        var calls = tenCalls(() -> null);
        finish.countDown();
        for (var call : calls) {
            assertNull(call.get());
        }
        assertEquals(1, worked.get());
    }

    @Test
    void everybody_gets_the_same_exception() throws Exception {
        var error = new IllegalStateException("no database");
        var calls = tenCalls(() -> {
            throw error;
        });
        finish.countDown();
        for (var call : calls) {
            assertSame(error, assertThrows(ExecutionException.class, call::get).getCause());
        }
        assertEquals("fine", flights.run("k", () -> "fine"), "a failure is over too");
    }

    @Test
    void other_keys_do_not_wait() throws Exception {
        var call = threads.submit(() -> flights.run("k", slow(() -> "slow")));
        started.await();
        assertEquals("fast", flights.run("other", () -> "fast"));
        finish.countDown();
        assertEquals("slow", call.get());
        assertEquals(0, flights.joined());
    }

    @Test
    void work_that_needs_other_work() {
        assertEquals("a and b", flights.run("a", () -> "a and " + flights.run("b", () -> "b")));
        var e = assertThrows(IllegalStateException.class, () -> flights.run("a", () -> flights.run("a", () -> "never")));
        assertEquals("key a is waiting for itself", e.getMessage());
        assertEquals("free", flights.run("a", () -> "free"));
    }

    @Test
    void errors_are_shared_too() {
        var error = new StackOverflowError("deep");
        assertSame(error, assertThrows(StackOverflowError.class, () -> flights.run("k", () -> {
            throw error;
        })));
        assertEquals("free", flights.run("k", () -> "free"));
    }
}
