package dojo;

import java.util.List;
import java.util.Optional;
import java.util.function.Function;
import java.util.function.Predicate;

/** Values by a key that is computed from each value. */
public final class Catalog<K extends Comparable<K>, V> {
    private final Function<? super V, ? extends K> keyOf;

    public Catalog(Function<? super V, ? extends K> keyOf) {
        this.keyOf = keyOf;
    }

    public void add(V value) {
        throw new UnsupportedOperationException("todo add " + keyOf.apply(value));
    }

    public void replace(V value) {
        throw new UnsupportedOperationException("todo replace " + keyOf.apply(value));
    }

    public Optional<V> find(K key) {
        throw new UnsupportedOperationException("todo find " + key);
    }

    /** The values that match, in key order; unmodifiable. */
    public List<V> where(Predicate<? super V> filter) {
        throw new UnsupportedOperationException("todo where " + filter);
    }
}
