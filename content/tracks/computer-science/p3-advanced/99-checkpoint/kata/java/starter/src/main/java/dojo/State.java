package dojo;

import java.util.List;
import java.util.Map;

/**
 * One global state: every thread's program counter and registers, the shared variables, and which
 * thread holds each lock that is taken.
 */
public record State(
        List<Integer> pcs, List<Map<String, Integer>> registers, Map<String, Integer> shared, Map<String, Integer> holders) {
    public State {
        pcs = List.copyOf(pcs);
        registers = registers.stream().map(Map::copyOf).toList();
        shared = Map.copyOf(shared);
        holders = Map.copyOf(holders);
    }

    /** The value of a register; registers start at 0. */
    public int register(int thread, String name) {
        return registers.get(thread).getOrDefault(name, 0);
    }
}
