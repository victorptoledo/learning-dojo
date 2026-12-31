package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.Saga.Result;
import dojo.Saga.State;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

class SagaGradingTest {
    final List<String> log = new ArrayList<>();
    final List<String> journal = new ArrayList<>();
    /** How often "run a" or "undo a" still throws. */
    final Map<String, Integer> failures = new HashMap<>();
    String crashOn = "";

    class Fake implements Step {
        final String name;

        Fake(String name) {
            this.name = name;
        }

        @Override
        public String name() {
            return name;
        }

        @Override
        public void run() {
            act("run " + name);
        }

        @Override
        public void undo() {
            act("undo " + name);
        }

        void act(String what) {
            log.add(what);
            if (crashOn.equals(what)) {
                throw new StackOverflowError("the server is gone");
            }
            if (failures.merge(what, -1, Integer::sum) >= 0) {
                throw new IllegalStateException(what);
            }
        }
    }

    Result run() {
        return new Saga(Stream.of("a", "b", "c").<Step>map(Fake::new).toList(), journal).run();
    }

    void log(String... expected) {
        assertEquals(List.of(expected), log);
        log.clear();
    }

    @Test
    void everything_works() {
        assertEquals(new Result(State.DONE, null, List.of()), run());
        log("run a", "run b", "run c");
        assertEquals(List.of("ran a", "ran b", "ran c"), journal);
        assertEquals(State.DONE, run().state());
        log();
    }

    @Test
    void back_in_the_other_direction() {
        failures.put("run c", 1);
        assertEquals(new Result(State.UNDONE, "c", List.of()), run());
        log("run a", "run b", "run c", "undo b", "undo a");
        assertEquals(List.of("ran a", "ran b", "failed c", "undone b", "undone a"), journal);
        assertEquals(new Result(State.UNDONE, "c", List.of()), run(), "a finished saga stays finished");
        log();
    }

    @Test
    void the_first_step_fails() {
        failures.put("run a", 1);
        assertEquals(new Result(State.UNDONE, "a", List.of()), run());
        log("run a");
    }

    @Test
    void undoing_is_tried_three_times() {
        failures.put("run c", 1);
        failures.put("undo b", 2);
        assertEquals(State.UNDONE, run().state());
        log("run a", "run b", "run c", "undo b", "undo b", "undo b", "undo a");
    }

    @Test
    void stuck_but_the_others_are_undone() {
        failures.put("run c", 1);
        failures.put("undo b", 99);
        assertEquals(new Result(State.STUCK, "c", List.of("b")), run());
        log("run a", "run b", "run c", "undo b", "undo b", "undo b", "undo a");
        assertEquals(List.of("ran a", "ran b", "failed c", "stuck b", "undone a"), journal);
        assertEquals(new Result(State.STUCK, "c", List.of("b")), run());
        log();
    }

    @Test
    void after_a_crash_it_goes_on_forward() {
        crashOn = "run b";
        assertThrows(StackOverflowError.class, this::run);
        assertEquals(List.of("ran a"), journal);
        crashOn = "";
        log.clear();
        assertEquals(State.DONE, run().state());
        log("run b", "run c");
    }

    @Test
    void after_a_crash_it_goes_on_back() {
        failures.put("run c", 1);
        crashOn = "undo a";
        assertThrows(StackOverflowError.class, this::run);
        assertEquals(List.of("ran a", "ran b", "failed c", "undone b"), journal);
        crashOn = "";
        log.clear();
        assertEquals(new Result(State.UNDONE, "c", List.of()), run());
        log("undo a");
    }
}
