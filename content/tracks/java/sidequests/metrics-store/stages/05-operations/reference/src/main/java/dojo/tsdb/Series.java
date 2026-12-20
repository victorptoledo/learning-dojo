package dojo.tsdb;

import java.util.ArrayList;
import java.util.List;

/** A named series of points kept in chunks of {@link #CHUNK_POINTS}. See README.md. */
public final class Series {
    public static final int CHUNK_POINTS = 120;

    private final String name;
    private final List<Chunk> chunks = new ArrayList<>();
    private int size;

    public Series(String name) {
        this.name = name;
    }

    public String name() {
        return name;
    }

    public void append(long time, double value) {
        if (size > 0 && time <= lastTime()) {
            throw new IllegalArgumentException("time " + time + " is not after " + lastTime());
        }
        if (chunks.isEmpty() || chunks.getLast().size() == CHUNK_POINTS) {
            chunks.add(new Chunk());
        }
        chunks.getLast().append(time, value);
        size++;
    }

    public int size() {
        return size;
    }

    public int chunkCount() {
        return chunks.size();
    }

    public long bytesUsed() {
        long total = 0;
        for (Chunk chunk : chunks) {
            total += chunk.bytesUsed();
        }
        return total;
    }

    /** The time of the last point; the series must not be empty. */
    public long lastTime() {
        if (size == 0) {
            throw new IllegalStateException("the series is empty");
        }
        return chunks.getLast().lastTime();
    }

    /** The points with {@code from <= time < to}, in time order, decoding only the chunks needed. */
    public void range(long from, long to, PointConsumer consumer) {
        QueryEvent event = new QueryEvent();
        event.begin();
        int[] returned = new int[1];
        int[] scanned = scan(from, to, (time, value) -> {
            returned[0]++;
            consumer.accept(time, value);
        });
        commit(event, "range", from, to, scanned, returned[0]);
    }

    /** Decodes the chunks that may hold points of the range; how many chunks and points it decoded. */
    private int[] scan(long from, long to, PointConsumer consumer) {
        int[] scanned = new int[2];
        for (Chunk chunk : chunks) {
            if (chunk.lastTime() < from) {
                continue;
            }
            if (chunk.firstTime() >= to) {
                break;
            }
            scanned[0]++;
            scanned[1] += chunk.size();
            chunk.forEach((time, value) -> {
                if (time >= from && time < to) {
                    consumer.accept(time, value);
                }
            });
        }
        return scanned;
    }

    private void commit(QueryEvent event, String kind, long from, long to, int[] scanned, int returned) {
        event.end();
        if (event.shouldCommit()) {
            event.series = name;
            event.kind = kind;
            event.from = from;
            event.to = to;
            event.chunksScanned = scanned[0];
            event.pointsScanned = scanned[1];
            event.returned = returned;
            event.commit();
        }
    }

    /** One bucket for every {@code step} from {@code from} that holds at least one point. */
    public List<Bucket> downsample(long from, long to, long step, Aggregate aggregate) {
        if (step <= 0 || to < from) {
            throw new IllegalArgumentException("need step > 0 and from <= to");
        }
        QueryEvent event = new QueryEvent();
        event.begin();
        List<Bucket> buckets = new ArrayList<>();
        Accumulator current = new Accumulator(aggregate);
        int[] scanned = scan(from, to, (time, value) -> {
            long start = from + Math.floorDiv(time - from, step) * step;
            if (current.count > 0 && start != current.start) {
                buckets.add(current.bucket());
                current.reset();
            }
            current.start = start;
            current.add(value);
        });
        if (current.count > 0) {
            buckets.add(current.bucket());
        }
        commit(event, "downsample", from, to, scanned, buckets.size());
        return buckets;
    }

    private static final class Accumulator {
        private final Aggregate aggregate;
        long start;
        long count;
        double sum;
        double min;
        double max;
        double last;

        Accumulator(Aggregate aggregate) {
            this.aggregate = aggregate;
        }

        void add(double value) {
            min = count == 0 ? value : Math.min(min, value);
            max = count == 0 ? value : Math.max(max, value);
            sum += value;
            last = value;
            count++;
        }

        void reset() {
            count = 0;
            sum = 0;
        }

        Bucket bucket() {
            double value = switch (aggregate) {
                case COUNT -> count;
                case SUM -> sum;
                case MIN -> min;
                case MAX -> max;
                case AVG -> sum / count;
                case LAST -> last;
            };
            return new Bucket(start, value);
        }
    }

    List<Chunk> chunks() {
        return chunks;
    }

    void restore(List<Chunk> restored) {
        chunks.clear();
        chunks.addAll(restored);
        size = 0;
        for (Chunk chunk : restored) {
            size += chunk.size();
        }
    }

    /** Drops the chunks that end before {@code cutoff}, except the last one; the points dropped. */
    int dropBefore(long cutoff) {
        int dropped = 0;
        while (chunks.size() > 1 && chunks.getFirst().lastTime() < cutoff) {
            dropped += chunks.removeFirst().size();
        }
        size -= dropped;
        return dropped;
    }
}
