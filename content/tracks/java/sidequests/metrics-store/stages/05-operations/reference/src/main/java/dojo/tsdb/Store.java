package dojo.tsdb;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.EOFException;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.LongAdder;
import java.util.concurrent.locks.ReentrantReadWriteLock;
import java.util.regex.Pattern;
import java.util.zip.CRC32;

/** Many series, safe to use from many threads. See README.md. */
public final class Store {
    private static final Pattern NAME = Pattern.compile("[a-z0-9_.]{1,200}");
    static final int MAGIC = 0x54534442; // "TSDB"
    static final int VERSION = 1;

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

    /** Writes every series to {@code file}, replacing it atomically. */
    public void save(Path file) throws IOException {
        ByteArrayOutputStream buffer = new ByteArrayOutputStream();
        DataOutputStream out = new DataOutputStream(buffer);
        out.writeInt(MAGIC);
        out.writeInt(VERSION);
        List<String> names = names();
        out.writeInt(names.size());
        for (String name : names) {
            Entry entry = entries.get(name);
            entry.lock().readLock().lock();
            try {
                List<Chunk> chunks = entry.series().chunks();
                out.writeUTF(name);
                out.writeInt(chunks.size());
                for (Chunk chunk : chunks) {
                    out.writeInt(chunk.size());
                    out.writeInt(chunk.bitLength());
                    out.write(chunk.toBytes());
                }
            } finally {
                entry.lock().readLock().unlock();
            }
        }
        CRC32 crc = new CRC32();
        crc.update(buffer.toByteArray());
        out.writeInt((int) crc.getValue());
        Path temporary = file.resolveSibling(file.getFileName() + ".tmp");
        try {
            Files.write(temporary, buffer.toByteArray());
            Files.move(temporary, file, StandardCopyOption.ATOMIC_MOVE,
                    StandardCopyOption.REPLACE_EXISTING);
        } finally {
            Files.deleteIfExists(temporary);
        }
    }

    /** A store read back from a snapshot that {@link #save(Path)} wrote. */
    public static Store load(Path file) throws IOException {
        byte[] bytes = Files.readAllBytes(file);
        if (bytes.length < 16) {
            throw new CorruptSnapshotException("too short");
        }
        CRC32 crc = new CRC32();
        crc.update(bytes, 0, bytes.length - 4);
        int stored = ((bytes[bytes.length - 4] & 0xFF) << 24) | ((bytes[bytes.length - 3] & 0xFF) << 16)
                | ((bytes[bytes.length - 2] & 0xFF) << 8) | (bytes[bytes.length - 1] & 0xFF);
        if (stored != (int) crc.getValue()) {
            throw new CorruptSnapshotException("checksum mismatch");
        }
        DataInputStream in = new DataInputStream(new ByteArrayInputStream(bytes, 0, bytes.length - 4));
        Store store = new Store();
        try {
            if (in.readInt() != MAGIC) {
                throw new CorruptSnapshotException("not a snapshot");
            }
            int version = in.readInt();
            if (version != VERSION) {
                throw new CorruptSnapshotException("unsupported version " + version);
            }
            int count = in.readInt();
            String previous = null;
            for (int s = 0; s < count; s++) {
                String name = in.readUTF();
                if (!NAME.matcher(name).matches() || (previous != null && name.compareTo(previous) <= 0)) {
                    throw new CorruptSnapshotException("bad series name " + name);
                }
                previous = name;
                int chunkCount = in.readInt();
                if (chunkCount < 1) {
                    throw new CorruptSnapshotException("series " + name + " has no chunks");
                }
                List<Chunk> chunks = new ArrayList<>();
                for (int c = 0; c < chunkCount; c++) {
                    int points = in.readInt();
                    int bitLength = in.readInt();
                    if (bitLength < 0 || bitLength > in.available() * 8) {
                        throw new CorruptSnapshotException("bad chunk length");
                    }
                    Chunk chunk = Chunk.fromBytes(points, bitLength, in.readNBytes((bitLength + 7) / 8));
                    if (!chunks.isEmpty() && chunk.firstTime() <= chunks.getLast().lastTime()) {
                        throw new CorruptSnapshotException("chunks of " + name + " out of order");
                    }
                    chunks.add(chunk);
                }
                Series series = new Series(name);
                series.restore(chunks);
                store.entries.put(name, new Entry(series, new ReentrantReadWriteLock()));
            }
            if (in.available() != 0) {
                throw new CorruptSnapshotException("bytes after the last series");
            }
        } catch (EOFException e) {
            throw new CorruptSnapshotException("truncated");
        }
        return store;
    }

    /** Drops whole chunks that end before {@code cutoff}, never a series' last chunk; the points dropped. */
    public long retain(long cutoff) {
        long dropped = 0;
        for (Entry entry : entries.values()) {
            entry.lock().writeLock().lock();
            try {
                dropped += entry.series().dropBefore(cutoff);
            } finally {
                entry.lock().writeLock().unlock();
            }
        }
        return dropped;
    }
}
