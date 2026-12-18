package dojo;

import java.util.Iterator;

/** A rectangle of cells such as A1:C2. */
public final class Range implements Iterable<String> {
    public static Range parse(String text) {
        throw new UnsupportedOperationException("todo");
    }

    /** todo: walk the names row by row, computing each one as it goes. */
    @Override
    public Iterator<String> iterator() {
        throw new UnsupportedOperationException("todo");
    }
}
