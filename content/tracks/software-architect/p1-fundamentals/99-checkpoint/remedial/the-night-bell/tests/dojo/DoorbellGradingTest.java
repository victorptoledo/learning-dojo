package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Clock;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class DoorbellGradingTest {
    static final ZoneId ZONE = ZoneId.of("America/Sao_Paulo");
    final List<Integer> rings = new ArrayList<>();
    final MemoryDiary diary = new MemoryDiary();

    void pressAt(Diary diary, String localTime) {
        Instant instant = LocalDateTime.parse("2030-01-01T" + localTime).atZone(ZONE).toInstant();
        new Doorbell(rings::add, diary, Clock.fixed(instant, ZONE)).press();
    }

    @Test
    void day_and_night_have_exact_borders() {
        pressAt(diary, "06:59:59");
        assertEquals(List.of(), rings);
        pressAt(diary, "07:00");
        pressAt(diary, "20:59:59");
        assertEquals(List.of(10, 10), rings);
        pressAt(diary, "21:00");
        assertEquals(List.of(10, 10), rings);
        assertEquals(List.of("2030-01-01T06:59:59 quiet hours", "2030-01-01T07:00 rang", "2030-01-01T20:59:59 rang", "2030-01-01T21:00 quiet hours"),
                diary.lines());
    }

    @Test
    void the_third_time_at_night() {
        for (String time : List.of("02:00", "02:04", "02:05", "02:06", "02:10:01", "02:30")) {
            pressAt(diary, time);
        }
        assertEquals(List.of(3, 3), rings);
        assertEquals(List.of("quiet hours", "quiet hours", "rang at night", "rang at night", "quiet hours", "quiet hours"),
                diary.lines().stream().map(line -> line.split(" ", 2)[1]).toList());
    }

    @Test
    void visits_of_the_day_count_too() {
        for (String time : List.of("20:58", "20:59", "21:01")) {
            pressAt(diary, time);
        }
        assertEquals(List.of(10, 10, 3), rings);
    }

    @Test
    void a_broken_diary() {
        Diary broken = new Diary() {
            @Override
            public void write(LocalDateTime when, String text) {
                throw new IllegalStateException("disk full");
            }

            @Override
            public long visitsSince(LocalDateTime time) {
                throw new IllegalStateException("disk full");
            }
        };
        pressAt(broken, "12:00");
        pressAt(broken, "02:00");
        assertEquals(List.of(10), rings);
    }

    @Test
    void the_rule_knows_no_technology() throws IOException {
        String source = Files.readString(Path.of("src/main/java/dojo/Doorbell.java"));
        for (String forbidden : List.of("System.", "now()", "java.io", "java.nio", "MemoryDiary")) {
            assertFalse(source.contains(forbidden), "Doorbell.java has " + forbidden);
        }
    }
}
