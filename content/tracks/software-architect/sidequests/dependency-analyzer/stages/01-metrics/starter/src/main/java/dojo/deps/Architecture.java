package dojo.deps;

import java.util.List;

/** Modules and their dependencies, read from text. See README.md. */
public final class Architecture {

    private Architecture() {
    }

    public static Architecture parse(String text) {
        throw new UnsupportedOperationException("todo: write parse");
    }

    public List<ModuleMetrics> metrics() {
        throw new UnsupportedOperationException("todo: write metrics");
    }
}
