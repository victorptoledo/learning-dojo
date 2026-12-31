package dojo;

import java.util.List;
import java.util.NoSuchElementException;
import java.util.Optional;
import java.util.TreeMap;
import java.util.function.Function;
import java.util.function.Predicate;

/** Values by a key that is computed from each value. */
public final class Catalog<K extends Comparable<K>, V> {
    private final Function<? super V, ? extends K> keyOf;
    private final TreeMap<K, V> values = new TreeMap<>();

    public Catalog(Function<? super V, ? extends K> keyOf) {
        this.keyOf = keyOf;
    }

    public void add(V value) {
        K key = keyOf.apply(value);
        if (values.putIfAbsent(key, value) != null) {
            throw new IllegalStateException("duplicate key " + key);
        }
    }

    public void replace(V value) {
        K key = keyOf.apply(value);
        if (values.replace(key, value) == null) {
            throw new NoSuchElementException("no " + key);
        }
    }

    public Optional<V> find(K key) {
        return Optional.ofNullable(values.get(key));
    }

    /** The values that match, in key order; unmodifiable. */
    public List<V> where(Predicate<? super V> filter) {
        return values.values().stream().<V>map(value -> value).filter(filter).toList();
    }
}
