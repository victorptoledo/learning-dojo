package dojo;

import java.util.function.Supplier;

/** Lets only one caller do the work for a key. The others share the result. */
public class SingleFlight<K, V> {
    public V run(K key, Supplier<V> work) {
        throw new UnsupportedOperationException("todo run");
    }

    public int joined() {
        throw new UnsupportedOperationException("todo joined");
    }
}
