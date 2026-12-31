package dojo;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class HealthTest {
    @Test
    void a_slow_database_is_no_reason_for_a_restart() {
        var health = new Health(1, 1);
        health.add("database", Health.Kind.READY, () -> false);
        health.run();
        assertTrue(health.live());
        assertFalse(health.ready());
    }
}
