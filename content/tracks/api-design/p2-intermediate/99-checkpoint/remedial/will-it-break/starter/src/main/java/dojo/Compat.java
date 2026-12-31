package dojo;

import java.util.List;

/** Finds changes that break clients. */
public class Compat {
    public static List<String> breaking(Shape before, Shape after) {
        throw new UnsupportedOperationException("todo breaking");
    }

    public static boolean needsMajor(Shape before, Shape after) {
        throw new UnsupportedOperationException("todo needsMajor");
    }
}
