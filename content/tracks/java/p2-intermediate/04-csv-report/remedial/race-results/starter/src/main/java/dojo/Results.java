package dojo;

import java.util.List;

/** Reads the file of the timing chip. */
public final class Results {
    private Results() {}

    /** The runs in input order, or a BadResultException for the first bad line. */
    public static List<Run> parse(String text) {
        throw new UnsupportedOperationException("todo parse " + text.length() + " characters");
    }
}
