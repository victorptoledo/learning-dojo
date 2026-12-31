package dojo;

import java.util.function.UnaryOperator;

/** The styles of a message, by name. */
public final class Styles {
    private Styles() {}

    /** The function of a style; IllegalArgumentException for an unknown name. */
    public static UnaryOperator<String> named(String name) {
        throw new UnsupportedOperationException("todo style " + name);
    }
}
