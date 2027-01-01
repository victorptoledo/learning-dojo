package dojo;

import java.util.List;

public final class RolloutController {
    private final List<Integer> steps;
    private int percent;

    public RolloutController(List<Integer> steps) {
        this.steps = steps;
    }

    public int percent() {
        return percent;
    }

    public int apply(Verdict verdict) {
        if (verdict.decision() == Decision.PROMOTE) {
            percent = steps.get(steps.indexOf(percent) + 1);
        }
        return percent;
    }

    public boolean finished() {
        return percent == 100;
    }

    public void reset() {
        percent = 0;
    }
}
