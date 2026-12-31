package dojo;

import java.util.HashMap;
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
        return combine(vector, Map.of(server, vector.getOrDefault(server, 0) + 1));
    }

    public static Order compare(Map<String, Integer> x, Map<String, Integer> y) {
        boolean inY = covers(y, x);
        boolean inX = covers(x, y);
        if (inX && inY) {
            return Order.SAME;
        }
        return inY ? Order.BEFORE : inX ? Order.AFTER : Order.CONFLICT;
    }

    private static boolean covers(Map<String, Integer> large, Map<String, Integer> small) {
        return small.entrySet().stream().allMatch(e -> large.getOrDefault(e.getKey(), 0) >= e.getValue());
    }

    public static Map<String, Integer> merge(Map<String, Integer> x, Map<String, Integer> y) {
        return combine(x, y);
    }

    private static Map<String, Integer> combine(Map<String, Integer> x, Map<String, Integer> y) {
        Map<String, Integer> result = new HashMap<>(x);
        y.forEach((server, count) -> result.merge(server, count, Math::max));
        return Map.copyOf(result);
    }
}
