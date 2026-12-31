package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.Slo.Alarm;
import dojo.Slo.Count;
import java.time.Duration;
import java.util.HashMap;
import java.util.Map;
import org.junit.jupiter.api.Test;

class SloGradingTest {
    final Slo slo = new Slo(0.999, 30);

    @Test
    void how_many_may_fail() {
        assertEquals(1, slo.allowed(1_000));
        assertEquals(0, slo.allowed(999));
        assertEquals(1, slo.allowed(1_999));
        assertEquals(0, slo.allowed(0));
        assertEquals(1, new Slo(0.9, 7).allowed(10));
        assertEquals(500, new Slo(0.95, 7).allowed(10_000));
        assertEquals(3, new Slo(0.7, 7).allowed(10));
    }

    @Test
    void what_is_left() {
        assertEquals(1.0, slo.left(new Count(0, 0)));
        assertEquals(1.0, slo.left(new Count(5_000, 0)));
        assertEquals(0.0, slo.left(new Count(10_000, 10)), 1e-6);
        assertEquals(-1.0, slo.left(new Count(10_000, 20)), 1e-6);
    }

    @Test
    void how_fast_it_burns() {
        assertEquals(0.0, slo.burnRate(new Count(0, 0)));
        assertEquals(1.0, slo.burnRate(new Count(1_000, 1)), 1e-6);
        assertEquals(1_000, slo.burnRate(new Count(50, 50)), 1e-6);
        assertEquals(30, slo.daysUntilEmpty(1), 1e-6);
        assertEquals(2.0833, slo.daysUntilEmpty(14.4), 1e-3);
        assertEquals(Double.POSITIVE_INFINITY, slo.daysUntilEmpty(0));
    }

    /** Rates for the windows, for example "1h=14.4 5m=20". All others are 0. */
    void alarm(Alarm expected, String rates) {
        Map<Duration, Count> counts = new HashMap<>();
        for (String rate : rates.split(" ")) {
            String[] parts = rate.split("=");
            Duration window = Duration.parse(parts[0].endsWith("d") ? "P" + parts[0].toUpperCase() : "PT" + parts[0].toUpperCase());
            counts.put(window, new Count(1_000_000, Math.round(Double.parseDouble(parts[1]) * 1_000)));
        }
        assertEquals(expected, slo.alarm(window -> counts.getOrDefault(window, new Count(1_000_000, 0))), rates);
    }

    @Test
    void wake_somebody_up() {
        alarm(Alarm.PAGE, "1h=14.4 5m=14.4");
        alarm(Alarm.PAGE, "6h=6 30m=6");
        alarm(Alarm.PAGE, "6h=7 30m=7 3d=2");
    }

    @Test
    void both_windows_must_burn() {
        alarm(Alarm.NONE, "1h=50 5m=0.1");
        alarm(Alarm.NONE, "1h=2 5m=500");
        alarm(Alarm.NONE, "1h=14.3 5m=14.4");
        alarm(Alarm.NONE, "6h=6 30m=5.9");
    }

    @Test
    void a_slow_fire_can_wait_until_the_morning() {
        alarm(Alarm.TICKET, "3d=1 6h=1");
        alarm(Alarm.TICKET, "3d=5 6h=5 30m=1 1h=20");
        alarm(Alarm.NONE, "3d=0.9 6h=5");
        alarm(Alarm.NONE, "3d=3 6h=0");
    }
}
