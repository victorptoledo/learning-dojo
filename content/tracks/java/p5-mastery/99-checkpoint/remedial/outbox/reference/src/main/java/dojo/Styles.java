package dojo;

import java.util.Map;
import java.util.function.UnaryOperator;

/** The styles of a message, by name. */
public final class Styles {
    private static final Map<String, UnaryOperator<String>> STYLES = Map.of(
            "plain", text -> text,
            "loud", text -> text.toUpperCase() + "!");

    private Styles() {}

    /** The function of a style; IllegalArgumentException for an unknown name. */
    public static UnaryOperator<String> named(String name) {
        UnaryOperator<String> style = STYLES.get(name);
        if (style == null) {
            throw new IllegalArgumentException("unknown style '" + name + "'");
        }
        return style;
    }
}
