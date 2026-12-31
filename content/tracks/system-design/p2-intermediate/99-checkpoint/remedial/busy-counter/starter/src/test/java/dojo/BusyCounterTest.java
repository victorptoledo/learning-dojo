package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.time.Duration;
import org.junit.jupiter.api.Test;

class BusyCounterTest {
    @Test
    void likes_of_many_people() {
        var counter = new BusyCounter(new Rows(), 4, Duration.ofSeconds(5), Clock.systemUTC());
        for (int i = 0; i < 1_234; i++) {
            counter.add("cat", "user" + i, 1);
        }
        assertEquals(1_234, counter.exact("cat"));
        assertEquals("1.2K", BusyCounter.text(1_234));
    }
}
