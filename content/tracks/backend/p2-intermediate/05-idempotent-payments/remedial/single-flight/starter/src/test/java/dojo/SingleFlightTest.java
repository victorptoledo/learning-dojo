package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class SingleFlightTest {
    @Test
    void one_after_the_other_is_no_cache() {
        var flights = new SingleFlight<String, Integer>();
        int[] work = {0};
        assertEquals(1, flights.run("report", () -> ++work[0]));
        assertEquals(2, flights.run("report", () -> ++work[0]));
        assertEquals(0, flights.joined());
    }
}
