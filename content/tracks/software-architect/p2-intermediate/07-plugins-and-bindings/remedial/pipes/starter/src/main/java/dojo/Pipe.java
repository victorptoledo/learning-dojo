package dojo;

import java.util.List;
import java.util.function.Function;
import java.util.function.Predicate;

/** A chain of small steps. */
public class Pipe<A, B> {
    public static <A> Pipe<A, A> start() {
        throw new UnsupportedOperationException("todo start");
    }

    public <C> Pipe<A, C> map(Function<B, C> f) {
        throw new UnsupportedOperationException("todo map");
    }

    public Pipe<A, B> filter(Predicate<B> p) {
        throw new UnsupportedOperationException("todo filter");
    }

    public <C> Pipe<A, C> split(Function<B, List<C>> f) {
        throw new UnsupportedOperationException("todo split");
    }

    public Pipe<A, List<B>> batch(int size) {
        throw new UnsupportedOperationException("todo batch");
    }

    public <C> Pipe<A, C> then(Pipe<B, C> next) {
        throw new UnsupportedOperationException("todo then");
    }

    public List<B> run(Iterable<A> values) {
        throw new UnsupportedOperationException("todo run");
    }
}
