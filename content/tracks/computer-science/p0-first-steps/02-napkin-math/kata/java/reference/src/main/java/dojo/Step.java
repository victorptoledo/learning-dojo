package dojo;

/** One line of a plan: an operation and how many times it runs, never negative. */
public record Step(Operation operation, long count) {
    public Step {
        if (count < 0) {
            throw new IllegalArgumentException("negative count for " + operation + ": " + count);
        }
    }
}
