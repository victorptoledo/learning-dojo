package dojo.tsdb;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.tsdb.Points.Point;
import java.io.IOException;
import java.nio.file.Path;
import java.util.List;
import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordedEvent;
import jdk.jfr.consumer.RecordingFile;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class Stage5OperationsTest {

    @TempDir
    Path dir;

    /** 1200 points, one a second: ten chunks. */
    private static Store store() {
        Store store = new Store();
        for (int i = 0; i < 1200; i++) {
            store.append("req.rate", 1_000L * i, i);
        }
        store.append("other", 1, 1);
        return store;
    }

    private List<RecordedEvent> record(Runnable queries) throws IOException {
        Path file = dir.resolve("queries.jfr");
        try (Recording recording = new Recording()) {
            recording.enable("dojo.tsdb.Query");
            recording.start();
            queries.run();
            recording.stop();
            recording.dump(file);
        }
        return RecordingFile.readAllEvents(file).stream()
                .filter(event -> event.getEventType().getName().equals("dojo.tsdb.Query"))
                .toList();
    }

    @Test
    void everyQueryIsAFlightRecorderEvent() throws IOException {
        Store store = store();
        List<RecordedEvent> events = record(() -> {
            StorePoints.of(store, "req.rate", 500_000, 505_000);
            store.downsample("req.rate", 0, 1_200_000, 60_000, Aggregate.AVG);
        });
        assertEquals(2, events.size());

        RecordedEvent range = events.get(0);
        assertEquals("req.rate", range.getString("series"));
        assertEquals("range", range.getString("kind"));
        assertEquals(500_000, range.getLong("from"));
        assertEquals(505_000, range.getLong("to"));
        assertEquals(1, range.getInt("chunksScanned"));
        assertEquals(120, range.getInt("pointsScanned"));
        assertEquals(5, range.getInt("returned"));

        RecordedEvent downsample = events.get(1);
        assertEquals("downsample", downsample.getString("kind"));
        assertEquals(10, downsample.getInt("chunksScanned"));
        assertEquals(1200, downsample.getInt("pointsScanned"));
        assertEquals(20, downsample.getInt("returned"));
    }

    @Test
    void aRangeAcrossAChunkBoundaryDecodesTwoChunks() throws IOException {
        Store store = store();
        List<RecordedEvent> events = record(() -> StorePoints.of(store, "req.rate", 119_000, 121_000));
        assertEquals(1, events.size());
        assertEquals(2, events.getFirst().getInt("chunksScanned"));
        assertEquals(2, events.getFirst().getInt("returned"));
    }

    @Test
    void unknownSeriesAndDisabledRecordingCostNothing() throws IOException {
        Store store = store();
        assertEquals(List.of(), record(() -> StorePoints.of(store, "nope", 0, 10)));
        assertEquals(5, StorePoints.of(store, "req.rate", 0, 5_000).size()); // no recording running
    }

    @Test
    void retainDropsWholeOldChunks() {
        Store store = store();
        long before = store.bytesUsed();
        // chunk k holds times [120_000 k, 120_000 k + 119_000]; the cutoff is inside chunk 3.
        assertEquals(360 + 0, store.retain(400_000));
        assertEquals(840, store.size("req.rate"));
        assertEquals(1, store.size("other"));
        assertTrue(store.bytesUsed() < before);
        assertEquals(List.of(new Point(360_000, 360)), StorePoints.of(store, "req.rate", 0, 361_000));
        assertEquals(0, store.retain(400_000));
    }

    @Test
    void retainNeverEmptiesASeries() {
        Store store = store();
        assertEquals(1080, store.retain(Long.MAX_VALUE));
        assertEquals(120, store.size("req.rate"));
        assertEquals(1, store.size("other"));
        assertTrue(store.append("req.rate", 1_200_000, 1));
        assertEquals(false, store.append("req.rate", 1_000, 1));
    }
}
