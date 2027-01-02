package dojo;

import static dojo.Checker.enabled;
import static dojo.Checker.explore;
import static dojo.Checker.initialState;
import static dojo.Checker.isFinal;
import static dojo.Checker.mutualExclusion;
import static dojo.Checker.replay;
import static dojo.Checker.step;
import static dojo.Checker.validate;
import static dojo.Operand.lit;
import static dojo.Operand.reg;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.Instr.Add;
import dojo.Instr.Assign;
import dojo.Instr.Cas;
import dojo.Instr.Critical;
import dojo.Instr.Jump;
import dojo.Instr.JumpIf;
import dojo.Instr.Load;
import dojo.Instr.Lock;
import dojo.Instr.Store;
import dojo.Instr.Unlock;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;

class CheckerGradingTest {
    private static final List<Instr> INCREMENT = List.of(new Load("r", "x"), new Add("r", lit(1)), new Store("x", reg("r")));
    private static final List<Instr> LOCKED_INCREMENT =
            List.of(new Lock("m"), new Load("r", "x"), new Add("r", lit(1)), new Store("x", reg("r")), new Unlock("m"));
    private static final List<Instr> CAS_INCREMENT = List.of(
            new Load("old", "x"),
            new Assign("new", reg("old")),
            new Add("new", lit(1)),
            new Cas("ok", "x", reg("old"), reg("new")),
            new JumpIf("ok", Comparison.EQUAL, lit(0), 0));
    private static final List<Instr> NAIVE_LOCK = List.of(
            new Load("r", "busy"),
            new JumpIf("r", Comparison.NOT_EQUAL, lit(0), 0),
            new Store("busy", lit(1)),
            new Critical(),
            new Store("busy", lit(0)));

    private static List<Instr> locksInOrder(String first, String second) {
        return List.of(new Lock(first), new Lock(second), new Critical(), new Unlock(second), new Unlock(first));
    }

    private static List<Instr> peterson(int me, int other) {
        return List.of(
                new Store("flag" + me, lit(1)),
                new Store("turn", lit(other)),
                new Load("f", "flag" + other),
                new JumpIf("f", Comparison.EQUAL, lit(0), 6),
                new Load("t", "turn"),
                new JumpIf("t", Comparison.NOT_EQUAL, lit(me), 2),
                new Critical(),
                new Store("flag" + me, lit(0)));
    }

    private static List<Instr> additions(int count) {
        return Collections.nCopies(count, new Add("r", lit(1)));
    }

    // ---- instructions -----------------------------------------------------------------------

    @Test
    void initial_state_of_three_threads() {
        State state = initialState(List.of(INCREMENT, INCREMENT, INCREMENT), Map.of("y", 7, "x", 1));
        assertEquals(List.of(0, 0, 0), state.pcs());
        assertEquals(Map.of("x", 1, "y", 7), state.shared());
        assertEquals(0, state.register(2, "r"));
        assertEquals(Map.of(), state.holders());
    }

    @Test
    void load_add_store() {
        List<List<Instr>> threads = List.of(INCREMENT);
        State state = replay(threads, Map.of("x", 41), List.of(0, 0));
        assertEquals(42, state.register(0, "r"));
        assertEquals(Map.of("x", 41), state.shared());
        state = step(threads, state, 0);
        assertEquals(Map.of("x", 42), state.shared());
        assertTrue(isFinal(threads, state));
    }

    @Test
    void operands_are_literals_or_registers() {
        List<List<Instr>> threads = List.of(List.of(
                new Assign("a", lit(5)),
                new Assign("b", reg("a")),
                new Add("b", reg("a")),
                new Store("x", reg("b")),
                new Store("y", lit(-3)),
                new Store("z", reg("never set"))));
        State state = replay(threads, Map.of("x", 0, "y", 0, "z", 9), Collections.nCopies(6, 0));
        assertEquals(10, state.register(0, "b"));
        assertEquals(Map.of("x", 10, "y", -3, "z", 0), state.shared());
    }

    @Test
    void cas_succeeds_and_fails() {
        // values that do not fit in the cache of small Integers
        List<List<Instr>> threads =
                List.of(List.of(new Cas("ok", "x", lit(100_000), lit(9)), new Cas("again", "x", lit(100_000), lit(5))));
        State state = replay(threads, Map.of("x", 100_000), List.of(0));
        assertEquals(Map.of("x", 9), state.shared());
        assertEquals(1, state.register(0, "ok"));
        state = step(threads, state, 0);
        assertEquals(Map.of("x", 9), state.shared());
        assertEquals(0, state.register(0, "again"));
    }

    @ParameterizedTest
    @CsvSource({
        "EQUAL, 3, true", "EQUAL, 4, false", "NOT_EQUAL, 4, true", "NOT_EQUAL, 3, false",
        "LESS, 4, true", "LESS, 3, false", "GREATER_OR_EQUAL, 3, true", "GREATER_OR_EQUAL, 4, false",
    })
    void conditional_jumps(Comparison comparison, int value, boolean jumps) {
        List<List<Instr>> threads = List.of(List.of(
                new Assign("r", lit(3)), new JumpIf("r", comparison, lit(value), 3), new Critical(), new Critical()));
        assertEquals(List.of(jumps ? 3 : 2), replay(threads, Map.of(), List.of(0, 0)).pcs());
    }

    @Test
    void a_jump_compares_with_a_register_and_can_finish_the_thread() {
        List<List<Instr>> threads = List.of(List.of(
                new Assign("a", lit(2)), new Assign("b", lit(2)), new JumpIf("a", Comparison.EQUAL, reg("b"), 4), new Critical()));
        assertTrue(isFinal(threads, replay(threads, Map.of(), List.of(0, 0, 0))));
        List<List<Instr>> jump = List.of(List.of(new Jump(2), new Critical()));
        assertTrue(isFinal(jump, replay(jump, Map.of(), List.of(0))));
    }

    @Test
    void a_lock_blocks_other_threads_only_while_held() {
        List<List<Instr>> threads = List.of(List.of(new Lock("m"), new Unlock("m")), List.of(new Lock("m")));
        State state = replay(threads, Map.of(), List.of(0));
        assertEquals(Map.of("m", 0), state.holders());
        assertEquals(List.of(0), enabled(threads, state));
        state = step(threads, state, 0);
        assertEquals(Map.of(), state.holders());
        assertEquals(List.of(1), enabled(threads, state));
    }

    @Test
    void unlocking_a_lock_you_do_not_hold_is_an_error() {
        List<List<Instr>> threads = List.of(List.of(new Lock("m")), List.of(new Unlock("m")));
        assertThrows(ProgramException.class, () -> step(threads, initialState(threads, Map.of()), 1));
        State held = replay(threads, Map.of(), List.of(0));
        assertThrows(ProgramException.class, () -> step(threads, held, 1));
    }

    @Test
    void step_does_not_change_the_given_state() {
        List<List<Instr>> threads = List.of(INCREMENT);
        State start = initialState(threads, Map.of("x", 5));
        State first = step(threads, start, 0);
        step(threads, first, 0);
        assertEquals(List.of(0), start.pcs());
        assertEquals(List.of(1), first.pcs());
        assertEquals(5, first.register(0, "r"));
    }

    @Test
    void finished_threads_are_not_enabled() {
        List<List<Instr>> threads = List.of(List.of(new Critical()), List.of(new Critical(), new Critical()));
        assertEquals(List.of(1), enabled(threads, replay(threads, Map.of(), List.of(0))));
        assertEquals(List.of(), enabled(threads, replay(threads, Map.of(), List.of(0, 1, 1))));
    }

    @Test
    void replay_refuses_a_thread_that_cannot_run() {
        List<List<Instr>> threads = List.of(List.of(new Lock("m")), List.of(new Lock("m")));
        assertThrows(IllegalArgumentException.class, () -> replay(threads, Map.of(), List.of(0, 1)));
        assertThrows(IllegalArgumentException.class, () -> replay(List.of(List.of(new Critical())), Map.of(), List.of(0, 0)));
    }

    // ---- validate ---------------------------------------------------------------------------

    static List<Instr> badInstructions() {
        return List.of(
                new Load("r", "nope"),
                new Store("nope", lit(1)),
                new Cas("ok", "nope", lit(0), lit(1)),
                new Jump(3),
                new Jump(-1),
                new JumpIf("r", Comparison.EQUAL, lit(0), 3));
    }

    @ParameterizedTest
    @MethodSource("badInstructions")
    void validate_names_the_bad_instruction(Instr bad) {
        List<List<Instr>> threads = List.of(List.of(new Critical()), List.of(new Critical(), bad));
        var error = assertThrows(IllegalArgumentException.class, () -> validate(threads, Map.of("x", 0)));
        assertTrue(error.getMessage().startsWith("thread 1, instruction 1: "), error.getMessage());
        assertThrows(IllegalArgumentException.class, () -> explore(threads, Map.of("x", 0)));
    }

    @Test
    void validate_accepts_good_programs() {
        validate(List.of(INCREMENT, CAS_INCREMENT, NAIVE_LOCK, List.of(new Jump(1))), Map.of("x", 0, "busy", 0));
    }

    // ---- explore ----------------------------------------------------------------------------

    @Test
    void lost_update() {
        Report report = explore(List.of(INCREMENT, INCREMENT), Map.of("x", 0));
        assertEquals(Set.of(1, 2), report.finalValues("x"));
        assertEquals(Optional.empty(), report.violation());
        assertEquals(Optional.empty(), report.deadlock());
    }

    @Test
    void a_lock_or_a_cas_loop_fixes_the_lost_update() {
        for (List<Instr> thread : List.of(LOCKED_INCREMENT, CAS_INCREMENT)) {
            Report report = explore(Collections.nCopies(3, thread), Map.of("x", 0));
            assertEquals(Set.of(3), report.finalValues("x"));
            assertEquals(Optional.empty(), report.deadlock());
            assertEquals(Optional.empty(), report.violation());
        }
    }

    @Test
    void locks_in_opposite_orders_deadlock() {
        List<List<Instr>> threads = List.of(locksInOrder("a", "b"), locksInOrder("b", "a"));
        Report report = explore(threads, Map.of());
        List<Integer> schedule = report.deadlock().orElseThrow();
        assertEquals(2, schedule.size());
        State stuck = replay(threads, Map.of(), schedule);
        assertEquals(List.of(), enabled(threads, stuck));
        assertFalse(isFinal(threads, stuck));
        assertEquals(Optional.empty(), report.violation());
        assertEquals(1, report.finals().size());
    }

    @Test
    void lock_ordering_removes_the_deadlock() {
        List<List<Instr>> threads = List.of(locksInOrder("a", "b"), locksInOrder("a", "b"));
        Report report = explore(threads, Map.of(), mutualExclusion(threads));
        assertEquals(Optional.empty(), report.deadlock());
        assertEquals(Optional.empty(), report.violation());
        assertEquals(1, report.finals().size());
    }

    @Test
    void a_thread_waiting_for_its_own_lock_deadlocks() {
        assertEquals(Optional.of(List.of(0)), explore(List.of(List.of(new Lock("m"), new Lock("m"))), Map.of()).deadlock());
    }

    @Test
    void a_naive_flag_lock_breaks_mutual_exclusion() {
        List<List<Instr>> threads = List.of(NAIVE_LOCK, NAIVE_LOCK);
        List<Integer> schedule = explore(threads, Map.of("busy", 0), mutualExclusion(threads)).violation().orElseThrow();
        assertEquals(6, schedule.size());
        assertFalse(mutualExclusion(threads).test(replay(threads, Map.of("busy", 0), schedule)));
    }

    @Test
    void peterson_keeps_mutual_exclusion_without_deadlock() {
        List<List<Instr>> threads = List.of(peterson(0, 1), peterson(1, 0));
        Report report = explore(threads, Map.of("flag0", 0, "flag1", 0, "turn", 0), mutualExclusion(threads));
        assertEquals(Optional.empty(), report.violation());
        assertEquals(Optional.empty(), report.deadlock());
        assertEquals(Set.of(0), report.finalValues("flag0"));
    }

    @Test
    void mutual_exclusion_counts_threads_at_a_critical_instruction() {
        List<List<Instr>> threads = List.of(List.of(new Critical()), List.of(new Critical()), List.of(new Store("x", lit(1))));
        State both = initialState(threads, Map.of("x", 0));
        assertFalse(mutualExclusion(threads).test(both));
        assertTrue(mutualExclusion(threads).test(step(threads, both, 0)));
    }

    @Test
    void the_reported_schedule_is_a_shortest_one() {
        // thread 0 sets x after 20 steps; thread 1 sets it at once
        List<Instr> slow = new ArrayList<>(additions(20));
        slow.add(new Store("x", lit(1)));
        Report report = explore(List.of(slow, List.of(new Store("x", lit(1)))), Map.of("x", 0), state -> state.shared().get("x") == 0);
        assertEquals(Optional.of(List.of(1)), report.violation());
    }

    @Test
    void a_program_error_is_a_violation_with_its_schedule() {
        List<List<Instr>> threads =
                List.of(List.of(new Critical(), new Critical()), List.of(new Lock("m"), new Critical(), new Unlock("n")));
        Report report = explore(threads, Map.of());
        assertEquals(Optional.of(List.of(1, 1, 1)), report.violation());
        assertThrows(ProgramException.class, () -> replay(threads, Map.of(), List.of(1, 1, 1)));
    }

    @Test
    void exploration_goes_on_after_a_violation() {
        Report report = explore(List.of(INCREMENT, INCREMENT), Map.of("x", 0), state -> state.shared().get("x") != 1);
        assertEquals(3, report.violation().orElseThrow().size());
        assertEquals(Set.of(1, 2), report.finalValues("x"));
    }

    @Test
    void the_initial_state_can_break_the_invariant() {
        assertEquals(Optional.of(List.of()), explore(List.of(INCREMENT), Map.of("x", 0), _ -> false).violation());
    }

    @ParameterizedTest
    @CsvSource({"1, 7, 8", "2, 5, 36", "3, 4, 125", "5, 3, 1024"})
    void repeated_states_are_merged(int threads, int steps, int states) {
        Report report = explore(Collections.nCopies(threads, additions(steps)), Map.of());
        assertEquals(states, report.states());
        assertEquals(1, report.finals().size());
    }

    @Test
    void a_deep_program() {
        List<Instr> loop = List.of(
                new Load("i", "n"), new Add("i", lit(1)), new Store("n", reg("i")), new JumpIf("i", Comparison.LESS, lit(3000), 0));
        Report report = explore(List.of(loop), Map.of("n", 0));
        assertEquals(12_001, report.states());
        assertEquals(Set.of(3000), report.finalValues("n"));
    }

    @Test
    void sixteen_thousand_states_in_a_few_seconds() {
        assertTimeoutPreemptively(Duration.ofSeconds(10), () ->
                assertEquals(15_625, explore(Collections.nCopies(6, additions(4)), Map.of()).states()));
    }

    @Test
    void the_limit_stops_a_state_explosion() {
        assertTimeoutPreemptively(Duration.ofSeconds(10), () -> assertThrows(
                StateSpaceTooLargeException.class,
                () -> explore(Collections.nCopies(8, additions(10)), Map.of(), _ -> true, 5_000)));
        assertEquals(16, explore(Collections.nCopies(2, additions(3)), Map.of(), _ -> true, 16).states());
        assertThrows(StateSpaceTooLargeException.class, () -> explore(Collections.nCopies(2, additions(3)), Map.of(), _ -> true, 15));
    }
}
