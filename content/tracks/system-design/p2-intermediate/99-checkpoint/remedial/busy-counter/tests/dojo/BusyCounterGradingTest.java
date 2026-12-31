package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.Executors;
import org.junit.jupiter.api.Test;

class BusyCounterGradingTest {
    static class MovingClock extends Clock {
        Instant now = Instant.parse("2030-01-01T00:00:00Z");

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

    final MovingClock clock = new MovingClock();
    final Rows rows = new Rows();
    final BusyCounter counter = new BusyCounter(rows, 4, Duration.ofSeconds(5), clock);

    @Test
    void the_writes_are_spread() {
        for (int i = 0; i < 1_000; i++) {
            counter.add("cat", "user" + i, 1);
        }
        assertEquals(Set.of("cat#0", "cat#1", "cat#2", "cat#3"), rows.all().keySet());
        assertTrue(rows.all().values().stream().allMatch(count -> count > 150), "uneven: " + rows.all());
        assertEquals(0, rows.reads.get(), "a like must not read");
    }

    @Test
    void the_same_user_goes_to_the_same_row() {
        String negative = "polygenelubricants"; // its hash code is the smallest int
        counter.add("cat", negative, 1);
        counter.add("cat", negative, -1);
        counter.add("cat", "a", 5);
        assertEquals(Map.of("cat#0", 0L, "cat#1", 5L), rows.all());
        assertEquals(5, counter.exact("cat"));
    }

    @Test
    void readers_see_a_number_that_can_be_a_little_old() {
        counter.add("cat", "a", 1);
        assertEquals(1, counter.about("cat"));
        counter.add("cat", "b", 1);
        clock.now = clock.now.plusSeconds(4);
        for (int i = 0; i < 100; i++) {
            assertEquals(1, counter.about("cat"));
        }
        assertEquals(4, rows.reads.get());
        clock.now = clock.now.plusSeconds(1);
        assertEquals(2, counter.about("cat"));
        assertEquals(8, rows.reads.get());
        assertEquals(0, counter.about("dog"));
    }

    @Test
    void the_owner_sees_the_truth_and_helps_the_others() {
        counter.about("cat");
        counter.add("cat", "a", 3);
        assertEquals(0, counter.about("cat"));
        assertEquals(3, counter.exact("cat"));
        int reads = rows.reads.get();
        clock.now = clock.now.plusSeconds(4);
        assertEquals(3, counter.about("cat"));
        assertEquals(reads, rows.reads.get());
    }

    @Test
    void numbers_for_people() {
        Map<Long, String> texts = Map.of(0L, "0", 999L, "999", 1_000L, "1.0K", 1_999L, "1.9K", 9_999L, "9.9K", 10_000L, "10K",
                999_999L, "999K", 1_000_000L, "1.0M", 340_900_000L, "340M");
        texts.forEach((count, text) -> assertEquals(text, BusyCounter.text(count)));
        assertEquals("1.0B", BusyCounter.text(1_000_000_000L));
        assertEquals("12B", BusyCounter.text(12_999_999_999L));
        assertEquals("1234B", BusyCounter.text(1_234_567_890_123L));
    }

    @Test
    void many_threads_lose_no_like() {
        try (var threads = Executors.newFixedThreadPool(8)) {
            for (int t = 0; t < 8; t++) {
                String user = "user" + t;
                threads.submit(() -> {
                    for (int i = 0; i < 5_000; i++) {
                        counter.add("cat", user + i, 1);
                        counter.about("cat");
                    }
                });
            }
        }
        assertEquals(40_000, counter.exact("cat"));
    }
}
