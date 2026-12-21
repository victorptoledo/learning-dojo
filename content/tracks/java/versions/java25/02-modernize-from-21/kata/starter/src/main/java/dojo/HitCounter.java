package dojo;

import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.locks.ReentrantLock;

/** Counts hits per key from many virtual threads. Written for Java 21. */
public final class HitCounter {
    // todo Java 25: this lock only avoided pinning on Java 21; synchronized is fine now
    private final ReentrantLock lock = new ReentrantLock();
    private final Map<String, Integer> counts = new HashMap<>();

    public void hit(String key) {
        lock.lock();
        try {
            counts.merge(key, 1, Integer::sum);
        } finally {
            lock.unlock();
        }
    }

    public int count(String key) {
        lock.lock();
        try {
            return counts.getOrDefault(key, 0);
        } finally {
            lock.unlock();
        }
    }
}
