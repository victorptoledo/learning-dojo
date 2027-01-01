package dojo;

import static dojo.Operation.DC_ROUND_TRIP;
import static dojo.Operation.RAM;
import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class LatencyTest {
    @Test
    void two_hundred_queries() {
        List<Step> plan = List.of(new Step(DC_ROUND_TRIP, 200), new Step(RAM, 4_000));
        assertEquals(100_400_000, Latency.costNs(plan));
        assertEquals("100 ms", Latency.human(Latency.costNs(plan)));
        assertEquals(DC_ROUND_TRIP, Latency.bottleneck(plan).operation());
    }

    @Test
    void microseconds() {
        assertEquals("1.5 µs", Latency.human(1500));
    }
}
