package dojo;

import java.util.List;

/** Runs steps, and takes them back when one fails. */
public class Saga {
    private static final int TRIES = 3;

    public enum State {
        DONE,
        UNDONE,
        STUCK
    }

    /** failed is null when no step failed. */
    public record Result(State state, String failed, List<String> stuck) {}

    private final List<Step> steps;
    private final List<String> journal;

    public Saga(List<Step> steps, List<String> journal) {
        this.steps = steps;
        this.journal = journal;
    }

    public Result run() {
        String failed = failed();
        if (failed == null) {
            failed = forward();
        }
        if (failed == null) {
            return new Result(State.DONE, null, List.of());
        }
        back();
        List<String> stuck = steps.reversed().stream().map(Step::name).filter(name -> happened("stuck", name)).toList();
        return new Result(stuck.isEmpty() ? State.UNDONE : State.STUCK, failed, stuck);
    }

    private boolean happened(String what, String name) {
        return journal.contains(what + " " + name);
    }

    private String failed() {
        return steps.stream().map(Step::name).filter(name -> happened("failed", name)).findFirst().orElse(null);
    }

    /** Returns the name of the step that failed, or null. */
    private String forward() {
        for (Step step : steps) {
            if (happened("ran", step.name())) {
                continue;
            }
            try {
                step.run();
            } catch (RuntimeException e) {
                journal.add("failed " + step.name());
                return step.name();
            }
            journal.add("ran " + step.name());
        }
        return null;
    }

    private void back() {
        for (Step step : steps.reversed()) {
            String name = step.name();
            if (happened("ran", name) && !happened("undone", name) && !happened("stuck", name)) {
                journal.add((undo(step) ? "undone " : "stuck ") + name);
            }
        }
    }

    private static boolean undo(Step step) {
        for (int attempt = 0; attempt < TRIES; attempt++) {
            try {
                step.undo();
                return true;
            } catch (RuntimeException e) {
                // try again
            }
        }
        return false;
    }
}
