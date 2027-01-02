package dojo;

import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.stream.Collectors;

/** What an exploration found; the schedules are lists of thread numbers. */
public record Report(int states, Set<State> finals, Optional<List<Integer>> violation, Optional<List<Integer>> deadlock) {
    /** The values that a shared variable can have when every thread has finished. */
    public Set<Integer> finalValues(String variable) {
        return finals.stream().map(state -> state.shared().get(variable)).collect(Collectors.toSet());
    }
}
