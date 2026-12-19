package dojo.tsdb;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.tsdb.Points.Point;
import java.util.List;
import org.junit.jupiter.api.Test;

class Stage2SeriesTest {

    private static List<Point> points(Series series, long from, long to) {
        Points points = new Points();
        series.range(from, to, points);
        return points.list;
    }

    /** Points at 0, 10, 20, ... with the value i. */
    private static Series every10(int count) {
        Series series = new Series("cpu.load");
        for (int i = 0; i < count; i++) {
            series.append(10L * i, i);
        }
        return series;
    }

    @Test
    void chunksHoldAHundredAndTwentyPoints() {
        Series series = every10(250);
        assertEquals("cpu.load", series.name());
        assertEquals(250, series.size());
        assertEquals(3, series.chunkCount());
        assertEquals(2490, series.lastTime());
        long expected = 0;
        for (int start = 0; start < 250; start += 120) {
            Chunk chunk = new Chunk();
            for (int i = start; i < Math.min(start + 120, 250); i++) {
                chunk.append(10L * i, i);
            }
            expected += chunk.bytesUsed();
        }
        assertEquals(expected, series.bytesUsed());
    }

    @Test
    void anEmptySeries() {
        Series series = new Series("empty");
        assertEquals(0, series.size());
        assertEquals(0, series.chunkCount());
        assertEquals(0, series.bytesUsed());
        assertEquals(List.of(), points(series, Long.MIN_VALUE, Long.MAX_VALUE));
        assertEquals(List.of(), series.downsample(0, 100, 10, Aggregate.SUM));
        assertThrows(IllegalStateException.class, series::lastTime);
    }

    @Test
    void timesMustGoForwardAcrossChunks() {
        Series series = every10(120);
        assertThrows(IllegalArgumentException.class, () -> series.append(1190, 0));
        assertEquals(1, series.chunkCount());
        series.append(1191, 7);
        assertEquals(2, series.chunkCount());
    }

    @Test
    void rangeIncludesFromAndExcludesTo() {
        Series series = every10(300);
        assertEquals(List.of(new Point(1190, 119), new Point(1200, 120), new Point(1210, 121)),
                points(series, 1190, 1220));
        assertEquals(List.of(new Point(1190, 119)), points(series, 1181, 1191));
        assertEquals(List.of(), points(series, 1181, 1190));
        assertEquals(List.of(), points(series, 5000, 6000));
        assertEquals(List.of(), points(series, 30, 30));
        assertEquals(300, points(series, Long.MIN_VALUE, Long.MAX_VALUE).size());
    }

    @Test
    void downsampleEveryAggregate() {
        Series series = every10(10); // times 0..90, values 0..9
        assertEquals(List.of(new Bucket(0, 3), new Bucket(30, 3), new Bucket(60, 3),
                new Bucket(90, 1)), series.downsample(0, 100, 30, Aggregate.COUNT));
        assertEquals(List.of(new Bucket(0, 3), new Bucket(30, 12), new Bucket(60, 21),
                new Bucket(90, 9)), series.downsample(0, 100, 30, Aggregate.SUM));
        assertEquals(List.of(new Bucket(0, 0), new Bucket(30, 3), new Bucket(60, 6),
                new Bucket(90, 9)), series.downsample(0, 100, 30, Aggregate.MIN));
        assertEquals(List.of(new Bucket(0, 2), new Bucket(30, 5), new Bucket(60, 8),
                new Bucket(90, 9)), series.downsample(0, 100, 30, Aggregate.MAX));
        assertEquals(List.of(new Bucket(0, 1), new Bucket(30, 4), new Bucket(60, 7),
                new Bucket(90, 9)), series.downsample(0, 100, 30, Aggregate.AVG));
        assertEquals(List.of(new Bucket(0, 2), new Bucket(30, 5), new Bucket(60, 8),
                new Bucket(90, 9)), series.downsample(0, 100, 30, Aggregate.LAST));
    }

    @Test
    void bucketsStartAtFromAndSkipEmptySteps() {
        Series series = new Series("gaps");
        series.append(5, 1);
        series.append(7, 2);
        series.append(48, 4);
        series.append(51, 8);
        assertEquals(List.of(new Bucket(3, 3), new Bucket(48, 12)),
                series.downsample(3, 60, 5, Aggregate.SUM));
        assertEquals(List.of(new Bucket(0, 3), new Bucket(40, 4), new Bucket(50, 8)),
                series.downsample(0, 60, 10, Aggregate.SUM));
        assertEquals(List.of(new Bucket(7, 2), new Bucket(47, 4)),
                series.downsample(7, 51, 10, Aggregate.SUM));
    }

    @Test
    void badStepsAndRangesAreRefused() {
        Series series = every10(5);
        assertThrows(IllegalArgumentException.class, () -> series.downsample(0, 10, 0, Aggregate.SUM));
        assertThrows(IllegalArgumentException.class, () -> series.downsample(10, 0, 5, Aggregate.SUM));
        assertEquals(List.of(), series.downsample(10, 10, 5, Aggregate.SUM));
    }
}
