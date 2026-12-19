package dojo.tsdb;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.tsdb.Points.Point;
import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.NoSuchFileException;
import java.nio.file.Path;
import java.util.List;
import java.util.zip.CRC32;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class Stage4SnapshotTest {

    @TempDir
    Path dir;

    private static Store sample() {
        Store store = new Store();
        for (int i = 0; i < 300; i++) {
            store.append("cpu.load", 1_000L * i, (i % 7) * 0.25);
        }
        store.append("mem.used", 5, Double.NaN);
        store.append("mem.used", 6, -0.0);
        return store;
    }

    private static byte[] withCrc(byte[] body) throws IOException {
        CRC32 crc = new CRC32();
        crc.update(body);
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        DataOutputStream out = new DataOutputStream(bytes);
        out.write(body);
        out.writeInt((int) crc.getValue());
        return bytes.toByteArray();
    }

    /** A snapshot of one series "x" with one point (time 7, value 1.5), written by hand. */
    private static byte[] handMade(int magic, int version) throws IOException {
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        DataOutputStream out = new DataOutputStream(bytes);
        out.writeInt(magic);
        out.writeInt(version);
        out.writeInt(1); // series
        out.writeUTF("x");
        out.writeInt(1); // chunks
        out.writeInt(1); // points
        out.writeInt(128); // bits
        out.writeLong(7);
        out.writeLong(Double.doubleToRawLongBits(1.5));
        return withCrc(bytes.toByteArray());
    }

    @Test
    void aSnapshotRoundTrips() throws IOException {
        Store store = sample();
        Path file = dir.resolve("store.tsdb");
        store.save(file);
        Store loaded = Store.load(file);
        assertEquals(store.names(), loaded.names());
        for (String name : store.names()) {
            assertEquals(StorePoints.of(store, name, Long.MIN_VALUE, Long.MAX_VALUE).toString(),
                    StorePoints.of(loaded, name, Long.MIN_VALUE, Long.MAX_VALUE).toString(), name);
        }
        assertEquals(store.bytesUsed(), loaded.bytesUsed());
        assertEquals(List.of(new Point(5, Double.NaN), new Point(6, -0.0)),
                StorePoints.of(loaded, "mem.used", 0, 10));
    }

    @Test
    void aLoadedStoreKeepsAppendingWithTheSameEncoding() throws IOException {
        Store store = sample();
        Path file = dir.resolve("store.tsdb");
        store.save(file);
        Store loaded = Store.load(file);
        for (Store s : List.of(store, loaded)) {
            assertTrue(s.append("cpu.load", 300_000, 9.75));
            assertTrue(s.append("cpu.load", 301_000, 9.75));
            assertEquals(false, s.append("mem.used", 6, 1));
        }
        assertEquals(store.bytesUsed(), loaded.bytesUsed());
        assertEquals(StorePoints.of(store, "cpu.load", 0, Long.MAX_VALUE),
                StorePoints.of(loaded, "cpu.load", 0, Long.MAX_VALUE));
    }

    @Test
    void theFormatIsTheOneInTheStatement() throws IOException {
        Path file = dir.resolve("hand.tsdb");
        Files.write(file, handMade(0x54534442, 1));
        Store loaded = Store.load(file);
        assertEquals(List.of("x"), loaded.names());
        assertEquals(List.of(new Point(7, 1.5)), StorePoints.of(loaded, "x", 0, 10));

        Store store = new Store();
        store.append("x", 7, 1.5);
        Path saved = dir.resolve("saved.tsdb");
        store.save(saved);
        assertArrayEquals(handMade(0x54534442, 1), Files.readAllBytes(saved));
    }

    @Test
    void anEmptyStoreSavesAndLoads() throws IOException {
        Path file = dir.resolve("empty.tsdb");
        new Store().save(file);
        assertEquals(16, Files.size(file));
        assertEquals(List.of(), Store.load(file).names());
    }

    @Test
    void saveReplacesTheFileAndLeavesNothingElse() throws IOException {
        Path file = dir.resolve("store.tsdb");
        Files.writeString(file, "an older snapshot");
        sample().save(file);
        Store.load(file);
        try (var files = Files.list(dir)) {
            assertEquals(List.of(file), files.toList());
        }
    }

    @Test
    void damagedFilesAreRefused() throws IOException {
        Path file = dir.resolve("store.tsdb");
        sample().save(file);
        byte[] good = Files.readAllBytes(file);

        byte[] flipped = good.clone();
        flipped[40] ^= 0x10;
        Files.write(file, flipped);
        assertThrows(CorruptSnapshotException.class, () -> Store.load(file));

        Files.write(file, java.util.Arrays.copyOf(good, good.length - 9));
        assertThrows(CorruptSnapshotException.class, () -> Store.load(file));

        Files.write(file, new byte[3]);
        assertThrows(CorruptSnapshotException.class, () -> Store.load(file));
    }

    @Test
    void badHeadersAndBodiesAreRefusedEvenWithAGoodChecksum() throws IOException {
        Path file = dir.resolve("bad.tsdb");
        Files.write(file, handMade(0x12345678, 1));
        assertEquals("not a snapshot",
                assertThrows(CorruptSnapshotException.class, () -> Store.load(file)).getMessage());
        Files.write(file, handMade(0x54534442, 2));
        assertTrue(assertThrows(CorruptSnapshotException.class, () -> Store.load(file))
                .getMessage().contains("version 2"));

        byte[] body = handMade(0x54534442, 1);
        byte[] truncated = withCrc(java.util.Arrays.copyOf(body, body.length - 4 - 3));
        Files.write(file, truncated);
        assertThrows(CorruptSnapshotException.class, () -> Store.load(file));

        byte[] extra = withCrc(java.util.Arrays.copyOf(body, body.length - 4 + 1));
        Files.write(file, extra);
        assertThrows(CorruptSnapshotException.class, () -> Store.load(file));
    }

    @Test
    void aMissingFileIsAnIoError() {
        assertThrows(NoSuchFileException.class, () -> Store.load(dir.resolve("none.tsdb")));
    }
}
