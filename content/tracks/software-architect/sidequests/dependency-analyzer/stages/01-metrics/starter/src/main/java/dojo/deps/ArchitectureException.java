package dojo.deps;

import java.util.List;

/** Every problem found in the description, in order. */
public final class ArchitectureException extends RuntimeException {

    private final List<String> problems;

    public ArchitectureException(List<String> problems) {
        super(String.join("; ", problems));
        this.problems = List.copyOf(problems);
    }

    public List<String> problems() {
        return problems;
    }
}
