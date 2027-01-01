package dojo;

import java.util.List;
import java.util.Map;
import java.util.function.Predicate;

/** An explicit-state model checker for small concurrent programs. */
public final class Checker {
    public static final int DEFAULT_MAX_STATES = 100_000;

    private Checker() {}

    /** Rejects unknown variables and bad jump targets. */
    public static void validate(List<List<Instr>> threads, Map<String, Integer> shared) {
        throw new UnsupportedOperationException("todo: write validate()");
    }

    public static State initialState(List<List<Instr>> threads, Map<String, Integer> shared) {
        throw new UnsupportedOperationException("todo: write initialState()");
    }

    /** The threads that can take a step: not finished, and not waiting for a lock. */
    public static List<Integer> enabled(List<List<Instr>> threads, State state) {
        throw new UnsupportedOperationException("todo: write enabled()");
    }

    /** The state after one atomic step of a thread. The given state is not changed. */
    public static State step(List<List<Instr>> threads, State state, int thread) {
        throw new UnsupportedOperationException("todo: write step()");
    }

    public static boolean isFinal(List<List<Instr>> threads, State state) {
        throw new UnsupportedOperationException("todo: write isFinal()");
    }

    /** Runs a schedule from the initial state; each thread in it must be enabled. */
    public static State replay(List<List<Instr>> threads, Map<String, Integer> shared, List<Integer> schedule) {
        throw new UnsupportedOperationException("todo: write replay()");
    }

    /** An invariant: at most one thread is at a critical instruction. */
    public static Predicate<State> mutualExclusion(List<List<Instr>> threads) {
        throw new UnsupportedOperationException("todo: write mutualExclusion()");
    }

    public static Report explore(List<List<Instr>> threads, Map<String, Integer> shared) {
        return explore(threads, shared, state -> true);
    }

    public static Report explore(List<List<Instr>> threads, Map<String, Integer> shared, Predicate<State> invariant) {
        return explore(threads, shared, invariant, DEFAULT_MAX_STATES);
    }

    /** Visits every reachable state once and reports shortest schedules to problems. */
    public static Report explore(
            List<List<Instr>> threads, Map<String, Integer> shared, Predicate<State> invariant, int maxStates) {
        throw new UnsupportedOperationException("todo: write explore()");
    }
}
