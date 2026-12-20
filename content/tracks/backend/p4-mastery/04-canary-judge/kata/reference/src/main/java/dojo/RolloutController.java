package dojo;

import java.util.List;

/** Walks a progressive rollout step by step, driven by the canary's verdicts. */
public final class RolloutController {
    private final List<Integer> steps;
    private int index = -1;
    private boolean rolledBack;

    public RolloutController(List<Integer> steps) {
        if (steps.isEmpty() || steps.getLast() != 100) {
            throw new IllegalArgumentException("the last step must be 100");
        }
        int previous = 0;
        for (int step : steps) {
            if (step <= previous || step > 100) {
                throw new IllegalArgumentException("steps must increase strictly between 1 and 100: " + steps);
            }
            previous = step;
        }
        this.steps = List.copyOf(steps);
    }

    public int percent() {
        return index < 0 ? 0 : steps.get(index);
    }

    public int apply(Verdict verdict) {
        switch (verdict.decision()) {
            case PROMOTE -> {
                if (rolledBack) {
                    throw new IllegalStateException("rolled back: reset before promoting again");
                }
                if (index < steps.size() - 1) {
                    index++;
                }
            }
            case HOLD -> {
            }
            case ROLLBACK -> {
                index = -1;
                rolledBack = true;
            }
        }
        return percent();
    }

    public boolean finished() {
        return percent() == 100;
    }

    /** A new release starts from zero. */
    public void reset() {
        index = -1;
        rolledBack = false;
    }
}
