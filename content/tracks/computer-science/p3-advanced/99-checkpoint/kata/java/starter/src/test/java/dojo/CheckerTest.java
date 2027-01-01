package dojo;

import static dojo.Operand.lit;
import static dojo.Operand.reg;
import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.Instr.Add;
import dojo.Instr.Load;
import dojo.Instr.Store;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import org.junit.jupiter.api.Test;

class CheckerTest {
    private static final List<Instr> INCREMENT = List.of(new Load("r", "x"), new Add("r", lit(1)), new Store("x", reg("r")));
    private static final List<List<Instr>> THREADS = List.of(INCREMENT, INCREMENT);

    @Test
    void one_step_of_one_thread() {
        State start = Checker.initialState(THREADS, Map.of("x", 7));
        State after = Checker.step(THREADS, start, 1);
        assertEquals(List.of(0, 1), after.pcs());
        assertEquals(7, after.register(1, "r"));
        assertEquals(List.of(0, 0), start.pcs());
        assertEquals(List.of(0, 1), Checker.enabled(THREADS, after));
    }

    @Test
    void count_plus_plus_loses_updates() {
        Report report = Checker.explore(THREADS, Map.of("x", 0));
        assertEquals(Set.of(1, 2), report.finalValues("x"));
        assertEquals(Optional.empty(), report.deadlock());
    }
}
