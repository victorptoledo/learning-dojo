package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class TailLatencyGradingTest {
    @Test
    void the_average_hides_the_slow_one() {
        int[] millis = {10, 10, 10, 10, 10, 10, 10, 10, 10, 1000};
        assertEquals(109, TailLatency.average(millis));
        assertEquals(10, TailLatency.percentile(50, millis));
        assertEquals(10, TailLatency.percentile(90, millis));
        assertEquals(1000, TailLatency.percentile(91, millis));
        assertEquals(1.5, TailLatency.average(1, 2));
    }

    @Test
    void places_of_percentiles() {
        int[] hundred = IntStream.rangeClosed(1, 100).map(i -> 101 - i).toArray();
        for (int p = 1; p <= 100; p++) {
            assertEquals(p, TailLatency.percentile(p, hundred));
        }
        assertEquals(1, TailLatency.percentile(0, hundred));
        assertEquals(100, TailLatency.percentile(99.9, hundred));
        assertEquals(19, TailLatency.percentile(95, IntStream.rangeClosed(1, 20).toArray()));
        assertEquals(7, TailLatency.percentile(50, 7));
    }

    @Test
    void the_array_of_the_caller_stays() {
        int[] millis = {3, 1, 2};
        assertEquals(2, TailLatency.percentile(50, millis));
        assertArrayEquals(new int[] {3, 1, 2}, millis);
    }

    @Test
    void nothing_to_measure() {
        assertThrows(IllegalArgumentException.class, () -> TailLatency.average());
        assertThrows(IllegalArgumentException.class, () -> TailLatency.percentile(50));
        assertThrows(IllegalArgumentException.class, () -> TailLatency.percentile(101, 1));
        assertThrows(IllegalArgumentException.class, () -> TailLatency.percentile(-1, 1));
    }

    @Test
    void how_many_servers_a_page_may_ask() {
        assertEquals(0, TailLatency.slowPages(0.01, 0), 1e-12);
        assertEquals(0.01, TailLatency.slowPages(0.01, 1), 1e-12);
        assertEquals(5, TailLatency.mostServers(0.01, 0.05));
        assertEquals(0, TailLatency.mostServers(0.1, 0.05));
        assertEquals(1, TailLatency.mostServers(0.5, 0.5));
    }

    @Test
    void asking_twice_helps_a_lot() {
        double hedged = TailLatency.slowAfterHedge(0.01);
        assertEquals(0.0001, hedged, 1e-12);
        assertEquals(512, TailLatency.mostServers(hedged, 0.05));
        assertEquals(0.00995, TailLatency.slowPages(hedged, 100), 0.0001);
    }
}
