package dojo.guard;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.List;
import java.util.Objects;
import java.util.function.Supplier;

/** Runs the legacy and the new implementation side by side, answers with the legacy one, and counts differences. */
public final class ParallelRun<T> {

    public static final int KEEP = 5;

    private int samples;
    private int mismatches;
    private final Deque<String> recent = new ArrayDeque<>();

    public T run(String label, Supplier<T> legacy, Supplier<T> candidate) {
        T expected = legacy.get();
        samples++;
        String problem;
        try {
            T actual = candidate.get();
            problem = Objects.equals(expected, actual) ? null : label + ": expected " + expected + ", got " + actual;
        } catch (RuntimeException e) {
            problem = label + ": candidate failed: " + e.getMessage();
        }
        if (problem != null) {
            mismatches++;
            recent.addLast(problem);
            if (recent.size() > KEEP) {
                recent.removeFirst();
            }
        }
        return expected;
    }

    public int samples() {
        return samples;
    }

    public int mismatches() {
        return mismatches;
    }

    public List<String> recentMismatches() {
        return List.copyOf(recent);
    }

    public boolean readyToSwitch(int minSamples, double maxMismatchRate) {
        return samples >= minSamples && (double) mismatches / samples <= maxMismatchRate;
    }
}
