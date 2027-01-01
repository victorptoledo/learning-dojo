package dojo;

import java.util.List;

/** Validates and executes queries against the schema in the README, batching every level. */
public final class Executor {
    private final Store store;
    private final int maxDepth;

    public Executor(Store store, int maxDepth) {
        this.store = store;
        this.maxDepth = maxDepth;
    }

    public Result execute(List<Field> query) {
        throw new UnsupportedOperationException("todo: validate the query, then execute it");
    }
}
