package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import org.junit.jupiter.api.Test;

class BudgetTest {
    @Test
    void a_call_gets_only_what_is_left() {
        var budget = new Budget(Duration.ofSeconds(1), Clock.fixed(Instant.EPOCH, ZoneOffset.UTC));
        assertEquals(Duration.ofMillis(300), budget.timeout(Duration.ofMillis(300)));
        assertEquals(Duration.ofSeconds(1), budget.timeout(Duration.ofSeconds(3)));
    }
}
