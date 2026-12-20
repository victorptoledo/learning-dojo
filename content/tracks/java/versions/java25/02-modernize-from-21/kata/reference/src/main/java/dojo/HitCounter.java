package dojo;

import java.util.HashMap;
import java.util.Map;

/** Counts hits per key from many virtual threads. Since Java 24, synchronized does not pin them. */
public final class HitCounter {
    private final Map<String, Integer> counts = new HashMap<>();

    public synchronized void hit(String key) {
        counts.merge(key, 1, Integer::sum);
    }

    public synchronized int count(String key) {
        return counts.getOrDefault(key, 0);
    }
}
