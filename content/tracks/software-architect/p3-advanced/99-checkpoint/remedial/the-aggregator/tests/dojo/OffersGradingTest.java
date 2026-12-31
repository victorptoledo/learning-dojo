package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class OffersGradingTest {
    static class MovingClock extends Clock {
        Instant now = Instant.parse("2030-01-01T00:00:00Z");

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
    final List<String> sent = new ArrayList<>();
    final Offers offers = new Offers(Duration.ofSeconds(10), clock,
            b -> sent.add(b.request() + " " + b.shop() + " " + b.cents() + " " + b.answered() + "/" + b.asked()));

    void pass(int seconds) {
        clock.now = clock.now.plusSeconds(seconds);
        offers.tick();
    }

    void sent(String... lines) {
        assertEquals(List.of(lines), sent);
        sent.clear();
    }

    @Test
    void prices_ties_and_nothing() {
        offers.ask("a", Set.of("x", "y", "z"));
        offers.answer("a", "z", 5);
        offers.answer("a", "y", 5);
        offers.answer("a", "x", -1);
        sent("a y 5 3/3");
        offers.ask("b", Set.of("x"));
        offers.answer("b", "x", -7);
        sent("b null -1 1/1");
        offers.ask("c", Set.of("x", "y"));
        offers.answer("c", "x", 0);
        offers.answer("c", "y", -1);
        sent("c x 0 2/2");
        assertEquals(0, offers.waiting());
    }

    @Test
    void the_time_is_over() {
        offers.ask("b", Set.of("x", "y"));
        offers.ask("a", Set.of("x"));
        offers.answer("b", "y", 9);
        pass(9);
        sent();
        assertEquals(2, offers.waiting());
        pass(1);
        sent("b y 9 1/2", "a null -1 0/1");
        assertEquals(0, offers.waiting());
        pass(100);
        sent();
    }

    @Test
    void twice_and_strangers() {
        offers.ask("a", Set.of("x", "y"));
        offers.answer("a", "x", 5);
        offers.answer("a", "x", 1);
        offers.answer("a", "stranger", 1);
        offers.ask("a", Set.of("x"));
        sent();
        offers.answer("a", "y", 6);
        sent("a x 5 2/2");
    }

    @Test
    void too_late() {
        offers.ask("a", Set.of("x", "y"));
        pass(10);
        sent("a null -1 0/2");
        offers.answer("a", "x", 5);
        offers.ask("a", Set.of("x", "y"));
        offers.answer("a", "y", 5);
        pass(10);
        sent();
        assertEquals(0, offers.waiting());
    }

    @Test
    void after_the_time_but_before_the_tick() {
        offers.ask("a", Set.of("x"));
        clock.now = clock.now.plusSeconds(60);
        offers.answer("a", "x", 5);
        sent("a x 5 1/1");
    }

    @Test
    void an_answer_that_is_faster_than_the_question() {
        offers.answer("a", "x", 5);
        offers.answer("a", "x", 1);
        offers.answer("a", "stranger", 1);
        assertEquals(0, offers.waiting());
        pass(9);
        offers.ask("a", Set.of("x", "y"));
        assertEquals(1, offers.waiting());
        offers.answer("a", "y", 7);
        sent("a x 5 2/2");
        offers.answer("b", "x", 5);
        offers.ask("b", Set.of("x"));
        sent("b x 5 1/1");
    }

    @Test
    void a_question_that_never_comes() {
        offers.answer("a", "x", 5);
        pass(10);
        offers.ask("a", Set.of("x"));
        assertEquals(1, offers.waiting(), "the old answer was not forgotten");
        offers.answer("a", "x", 8);
        sent("a x 8 1/1");
    }

    @Test
    void a_receiver_that_fails() {
        int[] calls = {0};
        var fragile = new Offers(Duration.ofSeconds(10), clock, best -> {
            calls[0]++;
            throw new IllegalStateException("no network");
        });
        fragile.ask("a", Set.of("x"));
        try {
            fragile.answer("a", "x", 1);
        } catch (IllegalStateException e) {
            // the exception may reach the caller
        }
        clock.now = clock.now.plusSeconds(10);
        fragile.tick();
        fragile.answer("a", "x", 1);
        assertEquals(1, calls[0]);
        assertEquals(0, fragile.waiting());
    }
}
