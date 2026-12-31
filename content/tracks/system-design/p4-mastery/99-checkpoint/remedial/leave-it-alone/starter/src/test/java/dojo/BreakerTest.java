package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.time.Duration;
import org.junit.jupiter.api.Test;

class BreakerTest {
    @Test
    void after_two_failures_it_stops_asking() {
        int[] asked = {0};
        var breaker = new Breaker(2, 1.0, Duration.ofSeconds(30), Clock.systemUTC());
        for (int i = 0; i < 5; i++) {
            assertEquals("later", breaker.call(() -> {
                asked[0]++;
                throw new IllegalStateException("ill");
            }, () -> "later"));
        }
        assertEquals(2, asked[0]);
        assertEquals(Breaker.State.OPEN, breaker.state());
    }
}
