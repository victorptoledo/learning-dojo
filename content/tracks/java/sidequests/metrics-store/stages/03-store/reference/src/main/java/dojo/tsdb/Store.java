package dojo.tsdb;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.LongAdder;
import java.util.concurrent.locks.ReentrantReadWriteLock;
import java.util.regex.Pattern;

/** Many series, safe to use from many threads. See README.md. */
public final class Store {
    private static final Pattern NAME = Pattern.compile("[a-z0-9_.]{1,200}");

    private record Entry(Series series, ReentrantReadWriteLock lock) {}

    private final Map<String, Entry> entries = new ConcurrentHashMap<>();
    private final LongAdder rejected = new LongAdder();

    /** Adds a point; false, and counted in {@link #rejected()}, when it is not after the last one. */
    public boolean append(String name, long time, double value) {
        Entry entry = entries.computeIfAbsent(checkName(name),
                key -> new Entry(new Series(key), new ReentrantReadWriteLock()));
        entry.lock().writeLock().lock();
        try {
            Series series = entry.series();
            if (series.size() > 0 && time <= series.lastTime()) {
                rejected.increment();
                return false;
            }
            series.append(time, value);
            return true;
        } finally {
            entry.lock().writeLock().unlock();
        }
    }

    private static String checkName(String name) {
        if (name == null || !NAME.matcher(name).matches()) {
            throw new IllegalArgumentException("bad series name: " + name);
        }
        return name;
    }

    public long rejected() {
        return rejected.sum();
    }

    /** The names of the series, sorted. */
    public List<String> names() {
        return entries.keySet().stream().sorted().toList();
    }

    /** The number of points of a series; 0 for an unknown one. */
    public int size(String name) {
        Entry entry = entries.get(name);
        if (entry == null) {
            return 0;
        }
        entry.lock().readLock().lock();
        try {
            return entry.series().size();
        } finally {
            entry.lock().readLock().unlock();
        }
    }

    public long bytesUsed() {
        long total = 0;
        for (Entry entry : entries.values()) {
            entry.lock().readLock().lock();
            try {
                total += entry.series().bytesUsed();
            } finally {
                entry.lock().readLock().unlock();
            }
        }
        return total;
    }

    public void range(String name, long from, long to, PointConsumer consumer) {
        Entry entry = entries.get(name);
        if (entry == null) {
            return;
        }
        entry.lock().readLock().lock();
        try {
            entry.series().range(from, to, consumer);
        } finally {
            entry.lock().readLock().unlock();
        }
    }

    public List<Bucket> downsample(String name, long from, long to, long step, Aggregate aggregate) {
        Entry entry = entries.get(name);
        if (entry == null) {
            if (step <= 0 || to < from) {
                throw new IllegalArgumentException("need step > 0 and from <= to");
            }
            return List.of();
        }
        entry.lock().readLock().lock();
        try {
            return entry.series().downsample(from, to, step, aggregate);
        } finally {
            entry.lock().readLock().unlock();
        }
    }
}
