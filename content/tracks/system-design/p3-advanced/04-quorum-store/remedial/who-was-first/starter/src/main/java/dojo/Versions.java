package dojo;

import java.util.Map;

/** Vectors that count the writes of each server. */
public class Versions {
    public enum Order {
        SAME,
        BEFORE,
        AFTER,
        CONFLICT
    }

    public static Map<String, Integer> next(Map<String, Integer> vector, String server) {
        throw new UnsupportedOperationException("todo next");
    }

    public static Order compare(Map<String, Integer> x, Map<String, Integer> y) {
        throw new UnsupportedOperationException("todo compare");
    }

    public static Map<String, Integer> merge(Map<String, Integer> x, Map<String, Integer> y) {
        throw new UnsupportedOperationException("todo merge");
    }
}
