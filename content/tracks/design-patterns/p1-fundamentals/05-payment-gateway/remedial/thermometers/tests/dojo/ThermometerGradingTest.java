package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import org.junit.jupiter.api.Test;

class ThermometerGradingTest {
    static class MovingClock extends Clock {
        Instant now = Instant.parse("2030-01-01T00:00:00Z");

        void pass(int seconds) {
            now = now.plusSeconds(seconds);
        }

        @Override
        public Instant instant() {
            return now;
        }

        @Override
        public ZoneId getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(ZoneId zone) {
            return this;
        }
    }

    /** Gives 1, 2, 3 ... */
    static class Counting implements Thermometer {
        int asked;

        @Override
        public double celsius() {
            return ++asked;
        }
    }

    final MovingClock clock = new MovingClock();
    final Counting inner = new Counting();

    @Test
    void the_adapter_speaks_celsius() {
        assertEquals(0.0, new ProbeAdapter(new FahrenheitProbe(320)).celsius(), 1e-9);
        assertEquals(37.0, new ProbeAdapter(new FahrenheitProbe(986)).celsius(), 1e-9);
        assertEquals(-40.0, new ProbeAdapter(new FahrenheitProbe(-400)).celsius(), 1e-9);
    }

    @Test
    void a_broken_probe_is_an_exception() {
        var e = assertThrows(IllegalStateException.class, () -> new ProbeAdapter(new FahrenheitProbe(-9999)).celsius());
        assertEquals("probe is broken", e.getMessage());
    }

    @Test
    void the_cache_asks_again_when_the_answer_is_old() {
        Thermometer cached = new Cached(inner, Duration.ofSeconds(60), clock);
        assertEquals(1, cached.celsius());
        clock.pass(59);
        assertEquals(1, cached.celsius());
        clock.pass(1);
        assertEquals(2, cached.celsius());
        clock.pass(59);
        assertEquals(2, cached.celsius());
        assertEquals(2, inner.asked);
    }

    @Test
    void a_failure_is_not_remembered() {
        int[] calls = {0};
        Thermometer cached = new Cached(() -> {
            if (calls[0]++ == 0) {
                throw new IllegalStateException("probe is broken");
            }
            return 20;
        }, Duration.ofSeconds(60), clock);
        assertThrows(IllegalStateException.class, cached::celsius);
        assertEquals(20, cached.celsius());
    }

    @Test
    void the_mean_and_the_order_of_the_layers() {
        assertEquals(2, new Averaged(inner, 3).celsius());
        Thermometer inside = new Cached(new Averaged(inner, 3), Duration.ofSeconds(60), clock);
        assertEquals(5, inside.celsius());
        assertEquals(5, inside.celsius());
        assertEquals(6, inner.asked);
        Thermometer outside = new Averaged(new Cached(inner, Duration.ofSeconds(60), clock), 3);
        assertEquals(7, outside.celsius());
        assertEquals(7, inner.asked);
    }
}
