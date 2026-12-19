package dojo.tsdb;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.tsdb.Points.Point;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import org.junit.jupiter.api.Test;

class Stage1ChunkTest {

    private static List<Point> fill(Chunk chunk, List<Point> points) {
        for (Point point : points) {
            chunk.append(point.time(), point.value());
        }
        return points;
    }

    private static void assertSameBits(List<Point> expected, List<Point> actual) {
        assertEquals(expected.size(), actual.size());
        for (int i = 0; i < expected.size(); i++) {
            assertEquals(expected.get(i).time(), actual.get(i).time(), "time of point " + i);
            assertEquals(Double.doubleToRawLongBits(expected.get(i).value()),
                    Double.doubleToRawLongBits(actual.get(i).value()), "value bits of point " + i);
        }
    }

    @Test
    void anEmptyChunkUsesNothing() {
        Chunk chunk = new Chunk();
        assertEquals(0, chunk.size());
        assertEquals(0, chunk.bytesUsed());
        assertEquals(List.of(), Points.of(chunk));
        assertThrows(IllegalStateException.class, chunk::firstTime);
    }

    @Test
    void onePointTakesSixteenBytes() {
        Chunk chunk = new Chunk();
        chunk.append(1_746_000_000_000L, 21.5);
        assertEquals(16, chunk.bytesUsed());
        assertEquals(List.of(new Point(1_746_000_000_000L, 21.5)), Points.of(chunk));
        assertEquals(1_746_000_000_000L, chunk.firstTime());
        assertEquals(1_746_000_000_000L, chunk.lastTime());
    }

    @Test
    void aRegularConstantSeriesCostsTwoBitsAPoint() {
        Chunk chunk = new Chunk();
        List<Point> points = new ArrayList<>();
        for (int i = 0; i < 100; i++) {
            points.add(new Point(1_746_000_000_000L + 10_000L * i, 42.0));
        }
        fill(chunk, points);
        // 128 bits, then 4 + 64 + 1 for the second point, then 2 bits for each of the other 98.
        assertEquals((128 + 69 + 98 * 2 + 7) / 8, chunk.bytesUsed());
        assertSameBits(points, Points.of(chunk));
        assertEquals(1_746_000_990_000L, chunk.lastTime());
    }

    @Test
    void smallJitterUsesTheShortCodes() {
        Chunk chunk = new Chunk();
        // deltas 10000, 10000, 10003 (dod 3: 2+7 bits), 9_800 (dod -203: 3+9), 11_000 (dod 1200: 4+12)
        fill(chunk, List.of(new Point(0, 1), new Point(10_000, 1), new Point(20_000, 1),
                new Point(30_003, 1), new Point(39_803, 1), new Point(50_803, 1)));
        assertEquals((128 + 69 + 2 + 10 + 13 + 17 + 7) / 8, chunk.bytesUsed());
    }

    @Test
    void valuesReuseTheirBlockOfMeaningfulBits() {
        // 1.0 -> 3.0 opens a block of meaningful bits; 3.0 -> 2.0 fits inside it.
        List<Point> points = List.of(new Point(0, 1.0), new Point(1, 3.0), new Point(2, 2.0));
        Chunk chunk = new Chunk();
        fill(chunk, points);
        long first = Double.doubleToRawLongBits(1.0) ^ Double.doubleToRawLongBits(3.0);
        int leading = Math.min(Long.numberOfLeadingZeros(first), 31);
        int trailing = Long.numberOfTrailingZeros(first);
        long second = Double.doubleToRawLongBits(3.0) ^ Double.doubleToRawLongBits(2.0);
        assertTrue(Long.numberOfLeadingZeros(second) >= leading);
        assertTrue(Long.numberOfTrailingZeros(second) >= trailing);
        int meaningful = 64 - leading - trailing;
        // point 2: dod 1 (2 + 7), new block (2 + 5 + 6 + meaningful); point 3: dod 0, same block.
        int bits = 128 + (2 + 7) + (2 + 5 + 6 + meaningful) + 1 + (2 + meaningful);
        assertEquals((bits + 7) / 8, chunk.bytesUsed());
        assertSameBits(points, Points.of(chunk));
    }

    @Test
    void everyValueComesBackBitForBit() {
        List<Point> points = List.of(new Point(-5, -0.0), new Point(0, 0.0),
                new Point(1, Double.NaN), new Point(2, Double.POSITIVE_INFINITY),
                new Point(3, Double.NEGATIVE_INFINITY), new Point(4, Double.MIN_VALUE),
                new Point(5, -Double.MAX_VALUE), new Point(Long.MAX_VALUE / 2, 1e300),
                new Point(Long.MAX_VALUE / 2 + 1, 1e-300));
        Chunk chunk = new Chunk();
        fill(chunk, points);
        assertSameBits(points, Points.of(chunk));
        assertEquals(points.size(), chunk.size());
    }

    @Test
    void randomSeriesRoundTrip() {
        Random random = new Random(7);
        for (int run = 0; run < 50; run++) {
            List<Point> points = new ArrayList<>();
            long time = random.nextLong(-1_000_000_000L, 1_000_000_000L);
            double value = random.nextGaussian() * 100;
            for (int i = 0; i < 120; i++) {
                time += switch (random.nextInt(4)) {
                    case 0 -> 1_000;
                    case 1 -> 1 + random.nextInt(50);
                    case 2 -> random.nextInt(1, 5_000);
                    default -> random.nextLong(1, 1L << 40);
                };
                value = switch (random.nextInt(3)) {
                    case 0 -> value;
                    case 1 -> value + random.nextInt(-3, 4);
                    default -> random.nextDouble() * 1e6;
                };
                points.add(new Point(time, value));
            }
            Chunk chunk = new Chunk();
            fill(chunk, points);
            assertSameBits(points, Points.of(chunk));
        }
    }

    @Test
    void timesMustGoForward() {
        Chunk chunk = new Chunk();
        chunk.append(100, 1);
        assertThrows(IllegalArgumentException.class, () -> chunk.append(100, 2));
        assertThrows(IllegalArgumentException.class, () -> chunk.append(99, 2));
        assertEquals(1, chunk.size());
        chunk.append(101, 2);
        assertEquals(List.of(new Point(100, 1), new Point(101, 2)), Points.of(chunk));
    }
}
