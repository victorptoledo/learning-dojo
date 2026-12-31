package dojo;

import java.util.List;

/** Runs steps, and takes them back when one fails. */
public class Saga {
    public enum State {
        DONE,
        UNDONE,
        STUCK
    }

    /** failed is null when no step failed. */
    public record Result(State state, String failed, List<String> stuck) {}

    public Saga(List<Step> steps, List<String> journal) {
        // todo
    }

    public Result run() {
        throw new UnsupportedOperationException("todo run");
    }
}
