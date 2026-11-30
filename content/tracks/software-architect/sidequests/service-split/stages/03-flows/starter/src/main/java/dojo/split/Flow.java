package dojo.split;

import java.util.List;

/** A user request: it enters at one module, then makes these calls one after another. */
public record Flow(String name, String entry, List<Step> steps) {

    public Flow {
        steps = List.copyOf(steps);
    }

    /** One call of the flow and the work it costs the module called, in milliseconds. */
    public record Step(String from, String to, int workMs) {}
}
