package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import org.junit.jupiter.api.Test;

class ElasticLimitTest {
    @Test
    void a_slow_answer_makes_it_careful() {
        var limit = new ElasticLimit(10, 1, 100, Duration.ofMillis(200));
        assertTrue(limit.tryAcquire());
        limit.release(Duration.ofMillis(900), true);
        assertEquals(7, limit.limit());
        for (int i = 0; i < 7; i++) {
            assertTrue(limit.tryAcquire());
        }
        assertFalse(limit.tryAcquire());
    }
}
