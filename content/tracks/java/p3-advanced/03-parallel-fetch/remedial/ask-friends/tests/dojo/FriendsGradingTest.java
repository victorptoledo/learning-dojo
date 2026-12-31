package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.Collections;
import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;

@Timeout(8)
class FriendsGradingTest {
    private static final Duration LONG = Duration.ofSeconds(5);

    private final AtomicInteger interrupted = new AtomicInteger();

    private <T> Callable<T> after(int millis, Callable<T> then) {
        return () -> {
            try {
                Thread.sleep(millis);
            } catch (InterruptedException e) {
                interrupted.incrementAndGet();
                throw e;
            }
            return then.call();
        };
    }

    private static <T> T fail(String reason) {
        throw new IllegalStateException(reason);
    }

    private static long millisSince(long start) {
        return (System.nanoTime() - start) / 1_000_000;
    }

    @Test
    void the_first_answer_wins_and_the_rest_are_interrupted() throws Exception {
        long start = System.nanoTime();
        var answer = Friends.ask(List.of(after(4000, () -> "slow"), after(50, () -> "quick"),
                after(4000, () -> "slow too")), LONG);
        assertEquals(new Answer.Found<>("quick"), answer);
        assertTrue(millisSince(start) < 2000, "ask waited for the slow friends");
        assertEquals(2, interrupted.get());
    }

    @Test
    void a_failure_does_not_end_the_search() throws Exception {
        var answer = Friends.ask(List.of(() -> fail("busy"), after(80, () -> "knows")), LONG);
        assertEquals(new Answer.Found<>("knows"), answer);
    }

    @Test
    void the_reasons_are_in_the_order_of_the_friends() throws Exception {
        var answer = Friends.ask(List.<Callable<String>>of(after(120, () -> fail("busy")),
                () -> fail("asleep"), after(60, () -> fail("on a plane"))), LONG);
        assertEquals(new Answer.NobodyKnew<String>(List.of("busy", "asleep", "on a plane")), answer);
    }

    @Test
    void nobody_to_ask() throws Exception {
        assertEquals(new Answer.NobodyKnew<String>(List.of()), Friends.<String>ask(List.of(), LONG));
    }

    @Test
    void one_deadline_for_everybody() throws Exception {
        long start = System.nanoTime();
        var answer = Friends.ask(List.<Callable<String>>of(after(100, () -> fail("busy")),
                after(200, () -> fail("asleep")), after(4000, () -> "slow"), after(4000, () -> "slow")),
                Duration.ofMillis(300));
        assertEquals(new Answer.TooLate<String>(), answer);
        long took = millisSince(start);
        assertTrue(took >= 280 && took < 1500, "ask took " + took + " ms, want about 300");
        assertEquals(2, interrupted.get());
    }

    @Test
    void each_friend_has_a_virtual_thread() throws Exception {
        var virtual = new AtomicBoolean();
        Friends.ask(List.of(() -> {
            virtual.set(Thread.currentThread().isVirtual());
            return 1;
        }), LONG);
        assertTrue(virtual.get());
    }

    @Test
    void a_thousand_friends_think_at_the_same_time() throws Exception {
        long start = System.nanoTime();
        var answer = Friends.ask(Collections.nCopies(1000, after(200, () -> fail("no"))), LONG);
        assertEquals(1000, ((Answer.NobodyKnew<Object>) answer).reasons().size());
        assertTrue(millisSince(start) < 3000, "the friends must think at the same time");
    }

    @Test
    void sentences() {
        assertEquals("The answer is 42", Friends.sentence(new Answer.Found<>(42)));
        assertEquals("Nobody knew: busy, asleep",
                Friends.sentence(new Answer.NobodyKnew<>(List.of("busy", "asleep"))));
        assertEquals("Too late", Friends.sentence(new Answer.TooLate<>()));
    }
}
