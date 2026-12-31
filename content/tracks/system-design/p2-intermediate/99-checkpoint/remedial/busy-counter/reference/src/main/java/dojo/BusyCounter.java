package dojo;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.stream.IntStream;

/** Counts with many rows, and reads with a small delay. */
public class BusyCounter {
    private record Known(long count, Instant until) {}

    private final Rows rows;
    private final int shards;
    private final Duration age;
    private final Clock clock;
    private final Map<String, Known> known = new ConcurrentHashMap<>();

    public BusyCounter(Rows rows, int shards, Duration age, Clock clock) {
        this.rows = rows;
        this.shards = shards;
        this.age = age;
        this.clock = clock;
    }

    public void add(String video, String user, int amount) {
        rows.add(row(video, Math.floorMod(user.hashCode(), shards)), amount);
    }

    private static String row(String video, int shard) {
        return video + "#" + shard;
    }

    /** The number for everybody. It can be a little old. */
    public long about(String video) {
        Known last = known.get(video);
        return last != null && clock.instant().isBefore(last.until()) ? last.count() : exact(video);
    }

    /** The number for the owner. */
    public long exact(String video) {
        long count = IntStream.range(0, shards).mapToLong(shard -> rows.read(row(video, shard))).sum();
        known.put(video, new Known(count, clock.instant().plus(age)));
        return count;
    }

    public static String text(long count) {
        if (count < 1_000) {
            return Long.toString(count);
        }
        String units = "KMB";
        int unit = 0;
        long size = 1_000;
        while (count / size >= 1_000 && unit < units.length() - 1) {
            size *= 1_000;
            unit++;
        }
        long tenths = count / (size / 10);
        return (tenths < 100 ? tenths / 10 + "." + tenths % 10 : Long.toString(tenths / 10)) + units.charAt(unit);
    }
}
