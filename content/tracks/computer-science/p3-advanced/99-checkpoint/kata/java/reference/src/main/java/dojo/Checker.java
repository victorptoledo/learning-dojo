package dojo;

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
import dojo.Operand.Lit;
import dojo.Operand.Reg;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.function.Predicate;
import java.util.stream.IntStream;

/** An explicit-state model checker for small concurrent programs. */
public final class Checker {
    public static final int DEFAULT_MAX_STATES = 100_000;

    private Checker() {}

    /** Rejects unknown variables and bad jump targets. */
    public static void validate(List<List<Instr>> threads, Map<String, Integer> shared) {
        for (int t = 0; t < threads.size(); t++) {
            List<Instr> code = threads.get(t);
            for (int i = 0; i < code.size(); i++) {
                String where = "thread " + t + ", instruction " + i + ": ";
                switch (code.get(i)) {
                    case Load load -> checkVariable(load.variable(), shared, where);
                    case Store store -> checkVariable(store.variable(), shared, where);
                    case Cas cas -> checkVariable(cas.variable(), shared, where);
                    case Jump jump -> checkTarget(jump.target(), code, where);
                    case JumpIf jump -> checkTarget(jump.target(), code, where);
                    case Assign _, Add _, Lock _, Unlock _, Critical _ -> {}
                }
            }
        }
    }

    public static State initialState(List<List<Instr>> threads, Map<String, Integer> shared) {
        return new State(Collections.nCopies(threads.size(), 0), Collections.nCopies(threads.size(), Map.of()), shared, Map.of());
    }

    /** The threads that can take a step: not finished, and not waiting for a lock. */
    public static List<Integer> enabled(List<List<Instr>> threads, State state) {
        return IntStream.range(0, threads.size())
                .filter(t -> state.pcs().get(t) < threads.get(t).size())
                .filter(t -> !(threads.get(t).get(state.pcs().get(t)) instanceof Lock(String name)
                        && state.holders().containsKey(name)))
                .boxed()
                .toList();
    }

    /** The state after one atomic step of a thread. The given state is not changed. */
    public static State step(List<List<Instr>> threads, State state, int thread) {
        int pc = state.pcs().get(thread);
        int next = pc + 1;
        Map<String, Integer> registers = new HashMap<>(state.registers().get(thread));
        Map<String, Integer> shared = new HashMap<>(state.shared());
        Map<String, Integer> holders = new HashMap<>(state.holders());
        switch (threads.get(thread).get(pc)) {
            case Load(String register, String variable) -> registers.put(register, shared.get(variable));
            case Store(String variable, Operand operand) -> shared.put(variable, value(operand, registers));
            case Assign(String register, Operand operand) -> registers.put(register, value(operand, registers));
            case Add(String register, Operand operand) -> registers.merge(register, value(operand, registers), Integer::sum);
            case Cas(String register, String variable, Operand expected, Operand replacement) -> {
                boolean swap = shared.get(variable) == value(expected, registers);
                if (swap) {
                    shared.put(variable, value(replacement, registers));
                }
                registers.put(register, swap ? 1 : 0);
            }
            case Lock(String name) -> holders.put(name, thread);
            case Unlock(String name) -> {
                if (!holders.remove(name, thread)) {
                    throw new ProgramException("thread " + thread + " unlocks " + name + ", which it does not hold");
                }
            }
            case Jump(int target) -> next = target;
            case JumpIf(String register, Comparison comparison, Operand operand, int target) -> {
                if (holds(registers.getOrDefault(register, 0), comparison, value(operand, registers))) {
                    next = target;
                }
            }
            case Critical() -> {}
        }
        return new State(with(state.pcs(), thread, next), with(state.registers(), thread, registers), shared, holders);
    }

    public static boolean isFinal(List<List<Instr>> threads, State state) {
        return IntStream.range(0, threads.size()).allMatch(t -> state.pcs().get(t) == threads.get(t).size());
    }

    /** Runs a schedule from the initial state; each thread in it must be enabled. */
    public static State replay(List<List<Instr>> threads, Map<String, Integer> shared, List<Integer> schedule) {
        State state = initialState(threads, shared);
        for (int thread : schedule) {
            if (!enabled(threads, state).contains(thread)) {
                throw new IllegalArgumentException("thread " + thread + " cannot run now");
            }
            state = step(threads, state, thread);
        }
        return state;
    }

    /** An invariant: at most one thread is at a critical instruction. */
    public static Predicate<State> mutualExclusion(List<List<Instr>> threads) {
        return state -> IntStream.range(0, threads.size())
                .filter(t -> state.pcs().get(t) < threads.get(t).size())
                .filter(t -> threads.get(t).get(state.pcs().get(t)) instanceof Critical)
                .count() <= 1;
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
        validate(threads, shared);
        return new Exploration(threads, invariant, maxStates).from(initialState(threads, shared));
    }

    private static void checkVariable(String variable, Map<String, Integer> shared, String where) {
        if (!shared.containsKey(variable)) {
            throw new IllegalArgumentException(where + "unknown variable " + variable);
        }
    }

    private static void checkTarget(int target, List<Instr> code, String where) {
        if (target < 0 || target > code.size()) {
            throw new IllegalArgumentException(where + "jump target " + target + " is outside the thread");
        }
    }

    private static int value(Operand operand, Map<String, Integer> registers) {
        return switch (operand) {
            case Lit(int value) -> value;
            case Reg(String name) -> registers.getOrDefault(name, 0);
        };
    }

    private static boolean holds(int a, Comparison comparison, int b) {
        return switch (comparison) {
            case EQUAL -> a == b;
            case NOT_EQUAL -> a != b;
            case LESS -> a < b;
            case GREATER_OR_EQUAL -> a >= b;
        };
    }

    private static <T> List<T> with(List<T> items, int index, T item) {
        List<T> copy = new ArrayList<>(items);
        copy.set(index, item);
        return copy;
    }

    /** A breadth-first search, so the first schedule found for a problem is a shortest one. */
    private static final class Exploration {
        /** How a state was first reached. */
        private record Arrival(State from, int thread) {}

        private final List<List<Instr>> threads;
        private final Predicate<State> invariant;
        private final int maxStates;
        private final Map<State, Arrival> arrivals = new HashMap<>();
        private final Deque<State> queue = new ArrayDeque<>();
        private final Set<State> finals = new HashSet<>();
        private List<Integer> violation;
        private List<Integer> deadlock;

        Exploration(List<List<Instr>> threads, Predicate<State> invariant, int maxStates) {
            this.threads = threads;
            this.invariant = invariant;
            this.maxStates = maxStates;
        }

        Report from(State start) {
            admit(start, null);
            while (!queue.isEmpty()) {
                State state = queue.remove();
                for (int thread : enabled(threads, state)) {
                    try {
                        State successor = step(threads, state, thread);
                        if (!arrivals.containsKey(successor)) {
                            // checks maxStates, stores the arrival, looks for problems, adds to the queue
                            admit(successor, new Arrival(state, thread));
                        }
                    } catch (ProgramException e) {
                        if (violation == null) {
                            violation = scheduleTo(state);
                            violation.add(thread);
                        }
                    }
                }
            }
            return new Report(arrivals.size(), finals, Optional.ofNullable(violation), Optional.ofNullable(deadlock));
        }

        private void admit(State state, Arrival arrival) {
            if (arrivals.size() == maxStates) {
                throw new StateSpaceTooLargeException(maxStates);
            }
            arrivals.put(state, arrival);
            queue.add(state);
            if (violation == null && !invariant.test(state)) {
                violation = scheduleTo(state);
            }
            if (isFinal(threads, state)) {
                finals.add(state);
            } else if (deadlock == null && enabled(threads, state).isEmpty()) {
                deadlock = scheduleTo(state);
            }
        }

        // walks the arrivals back to the start
        private List<Integer> scheduleTo(State state) {
            List<Integer> schedule = new ArrayList<>();
            for (Arrival a = arrivals.get(state); a != null; a = arrivals.get(a.from())) {
                schedule.add(a.thread());
            }
            Collections.reverse(schedule);
            return schedule;
        }
    }
}
