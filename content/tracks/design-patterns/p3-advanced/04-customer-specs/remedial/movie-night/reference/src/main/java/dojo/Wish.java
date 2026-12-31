package dojo;

import java.util.List;
import java.util.stream.Stream;

/** A rule for movies that can be combined with others. */
public interface Wish {
    boolean fits(Movie movie);

    /** The rule in words. */
    String text();

    default Wish and(Wish other) {
        return new And(this, other);
    }

    default Wish or(Wish other) {
        return new Or(this, other);
    }

    default Wish not() {
        return new Not(this);
    }

    /** Why the movie does not fit. Empty when it fits. */
    default List<String> missing(Movie movie) {
        return fits(movie) ? List.of() : List.of(text());
    }

    record And(Wish left, Wish right) implements Wish {
        @Override
        public boolean fits(Movie movie) {
            return left.fits(movie) && right.fits(movie);
        }

        @Override
        public String text() {
            return "(" + left.text() + " and " + right.text() + ")";
        }

        @Override
        public List<String> missing(Movie movie) {
            return Stream.concat(left.missing(movie).stream(), right.missing(movie).stream()).toList();
        }
    }

    record Or(Wish left, Wish right) implements Wish {
        @Override
        public boolean fits(Movie movie) {
            return left.fits(movie) || right.fits(movie);
        }

        @Override
        public String text() {
            return "(" + left.text() + " or " + right.text() + ")";
        }
    }

    record Not(Wish inner) implements Wish {
        @Override
        public boolean fits(Movie movie) {
            return !inner.fits(movie);
        }

        @Override
        public String text() {
            return "not " + inner.text();
        }
    }
}
