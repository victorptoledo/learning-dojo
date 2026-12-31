package dojo;

import java.util.List;

/** A rule for movies that can be combined with others. */
public interface Wish {
    boolean fits(Movie movie);

    /** The rule in words. */
    String text();

    default Wish and(Wish other) {
        throw new UnsupportedOperationException("todo and");
    }

    default Wish or(Wish other) {
        throw new UnsupportedOperationException("todo or");
    }

    default Wish not() {
        throw new UnsupportedOperationException("todo not");
    }

    /** Why the movie does not fit. Empty when it fits. */
    default List<String> missing(Movie movie) {
        throw new UnsupportedOperationException("todo missing");
    }
}
