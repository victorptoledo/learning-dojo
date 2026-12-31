package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class TailLatencyTest {
    @Test
    void a_hundred_fast_servers_make_a_slow_page() {
        assertEquals(0.634, TailLatency.slowPages(0.01, 100), 0.001);
    }
}
