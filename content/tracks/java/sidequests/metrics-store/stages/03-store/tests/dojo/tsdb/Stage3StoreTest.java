package dojo.tsdb;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.tsdb.Points.Point;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicLong;
import org.junit.jupiter.api.Test;

class Stage3StoreTest {

    @Test
    void seriesAreCreatedOnFirstAppend() {
        Store store = new Store();
        assertEquals(List.of(), store.names());
        assertTrue(store.append("mem.used", 10, 1));
        assertTrue(store.append("cpu.load", 10, 2));
        assertTrue(store.append("cpu.load", 20, 3));
        assertEquals(List.of("cpu.load", "mem.used"), store.names());
        assertEquals(2, store.size("cpu.load"));
        assertEquals(0, store.size("disk"));
        assertEquals(List.of(new Point(10, 2), new Point(20, 3)),
                StorePoints.of(store, "cpu.load", 0, 100));
        assertEquals(List.of(), StorePoints.of(store, "disk", 0, 100));
        assertEquals(List.of(new Bucket(0, 5)), store.downsample("cpu.load", 0, 100, 100, Aggregate.SUM));
        assertEquals(List.of(), store.downsample("disk", 0, 100, 100, Aggregate.SUM));
        assertTrue(store.bytesUsed() > 0);
    }

    @Test
    void latePointsAreRejectedAndCounted() {
        Store store = new Store();
        assertTrue(store.append("a", 10, 1));
        assertFalse(store.append("a", 10, 2));
        assertFalse(store.append("a", 5, 2));
        assertTrue(store.append("b", 5, 2));
        assertEquals(2, store.rejected());
        assertEquals(1, store.size("a"));
    }

    @Test
    void namesAreChecked() {
        Store store = new Store();
        for (String bad : new String[] {"", "CPU", "cpu load", "a/b", "x".repeat(201)}) {
            assertThrows(IllegalArgumentException.class, () -> store.append(bad, 1, 1), bad);
        }
        assertThrows(IllegalArgumentException.class, () -> store.append(null, 1, 1));
        assertTrue(store.append("ok_1.two", 1, 1));
        assertEquals(List.of("ok_1.two"), store.names());
        assertThrows(IllegalArgumentException.class,
                () -> store.downsample("disk", 0, 10, 0, Aggregate.SUM));
    }

    @Test
    void manyVirtualThreadsOnTheirOwnSeries() throws Exception {
        Store store = new Store();
        try (ExecutorService executor = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int t = 0; t < 200; t++) {
                String name = "worker." + t;
                executor.submit(() -> {
                    for (int i = 0; i < 500; i++) {
                        store.append(name, i, i * 0.5);
                    }
                });
            }
        }
        assertEquals(200, store.names().size());
        assertEquals(0, store.rejected());
        for (String name : store.names()) {
            assertEquals(500, store.size(name), name);
            assertEquals(new Point(499, 249.5), StorePoints.of(store, name, 499, 500).getFirst());
        }
    }

    @Test
    void manyVirtualThreadsOnOneSeriesNeverBreakItsOrder() throws Exception {
        Store store = new Store();
        AtomicLong clock = new AtomicLong();
        int threads = 100;
        int each = 300;
        try (ExecutorService executor = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int t = 0; t < threads; t++) {
                executor.submit(() -> {
                    for (int i = 0; i < each; i++) {
                        long time = clock.incrementAndGet();
                        store.append("shared", time, time);
                        if (i % 50 == 0) {
                            StorePoints.of(store, "shared", 0, Long.MAX_VALUE);
                        }
                    }
                });
            }
        }
        List<Point> points = StorePoints.of(store, "shared", 0, Long.MAX_VALUE);
        assertEquals(threads * each, points.size() + store.rejected());
        assertEquals(points.size(), store.size("shared"));
        for (int i = 1; i < points.size(); i++) {
            assertTrue(points.get(i).time() > points.get(i - 1).time(), "order at " + i);
            assertEquals((double) points.get(i).time(), points.get(i).value());
        }
    }
}
