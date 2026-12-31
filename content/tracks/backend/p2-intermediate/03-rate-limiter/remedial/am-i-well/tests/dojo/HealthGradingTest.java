package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.Health.Kind;
import java.util.HashMap;
import java.util.Map;
import org.junit.jupiter.api.Test;

class HealthGradingTest {
    final Health health = new Health(3, 2);
    final Map<String, Boolean> answers = new HashMap<>();

    void add(String name, Kind kind) {
        answers.put(name, true);
        health.add(name, kind, () -> answers.get(name));
    }

    void run(String name, String results) {
        for (char result : results.toCharArray()) {
            answers.put(name, result == '+');
            health.run();
        }
    }

    void state(String expected) {
        assertEquals(expected, (health.live() ? "live" : "dead") + " " + (health.ready() ? "ready" : "busy"));
    }

    @Test
    void not_ready_before_the_first_run() {
        add("db", Kind.READY);
        state("live busy");
        health.run();
        state("live ready");
        var empty = new Health(1, 1);
        empty.run();
        assertEquals(true, empty.ready());
    }

    @Test
    void one_failure_is_not_enough() {
        add("db", Kind.READY);
        run("db", "+--+--");
        state("live ready");
        run("db", "-");
        state("live busy");
        assertEquals("{db=down for 3 runs}", health.details().toString());
    }

    @Test
    void one_good_answer_is_not_enough_either() {
        add("db", Kind.READY);
        run("db", "-----");
        assertEquals("{db=down for 5 runs}", health.details().toString());
        run("db", "+");
        state("live busy");
        assertEquals("{db=down, getting better}", health.details().toString());
        run("db", "-+");
        state("live busy");
        run("db", "+");
        state("live ready");
        assertEquals("{db=up}", health.details().toString());
        run("db", "--");
        state("live ready");
        assertEquals("{db=up}", health.details().toString());
    }

    @Test
    void what_each_kind_means() {
        add("threads", Kind.LIVE);
        add("db", Kind.READY);
        add("disk", Kind.INFO);
        run("disk", "---");
        state("live ready");
        run("db", "---");
        state("live busy");
        run("threads", "---");
        state("dead busy");
        assertEquals("[db, disk, threads]", health.details().keySet().toString());
    }

    @Test
    void a_check_that_throws_has_failed() {
        var strict = new Health(1, 1);
        strict.add("a", Kind.LIVE, () -> {
            throw new IllegalStateException("no connection");
        });
        int[] asked = {0};
        strict.add("b", Kind.READY, () -> ++asked[0] > 0);
        strict.run();
        assertEquals(false, strict.live());
        assertEquals(1, asked[0], "the other checks must run too");
    }

    @Test
    void draining_is_no_illness() {
        add("db", Kind.READY);
        health.run();
        health.drain();
        state("live busy");
        health.run();
        state("live busy");
        assertThrows(IllegalArgumentException.class, () -> add("db", Kind.INFO));
    }
}
