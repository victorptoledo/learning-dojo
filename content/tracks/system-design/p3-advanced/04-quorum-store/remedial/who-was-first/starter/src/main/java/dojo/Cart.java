package dojo;

import java.util.List;
import java.util.Map;
import java.util.Set;

/** A shopping cart that can have several versions at once. */
public record Cart(List<Version> versions) {
    public record Version(Map<String, Integer> vector, Set<String> items) {}

    public static Cart empty() {
        throw new UnsupportedOperationException("todo empty");
    }

    /** A write of somebody who has seen this cart. */
    public Cart put(String server, Set<String> items) {
        throw new UnsupportedOperationException("todo put");
    }

    /** Puts two servers together again. */
    public Cart sync(Cart other) {
        throw new UnsupportedOperationException("todo sync");
    }

    public Set<String> items() {
        throw new UnsupportedOperationException("todo items");
    }
}
