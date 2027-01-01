package dojo;

/** One line of a plan: an operation and how many times it runs, never negative. */
public record Step(Operation operation, long count) {
    public Step {
        throw new UnsupportedOperationException("todo: reject a negative count");
    }
}
