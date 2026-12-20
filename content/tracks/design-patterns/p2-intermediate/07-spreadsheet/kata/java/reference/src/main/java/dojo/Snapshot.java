package dojo;

import java.util.Map;

/** An opaque memento: only the Sheet that made it can read it. */
public final class Snapshot {
    final Map<String, String> inputs;
    final Map<String, Style> styles;

    Snapshot(Map<String, String> inputs, Map<String, Style> styles) {
        this.inputs = Map.copyOf(inputs);
        this.styles = Map.copyOf(styles);
    }
}
