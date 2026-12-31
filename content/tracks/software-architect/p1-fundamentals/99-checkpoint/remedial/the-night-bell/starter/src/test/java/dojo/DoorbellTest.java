package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class DoorbellTest {
    @Test
    void three_in_the_morning_without_getting_up() {
        List<Integer> rings = new ArrayList<>();
        var diary = new MemoryDiary();
        new Doorbell(rings::add, diary, Clock.fixed(Instant.parse("2030-01-01T03:00:00Z"), ZoneOffset.UTC)).press();
        assertEquals(List.of(), rings);
        assertEquals(List.of("2030-01-01T03:00 quiet hours"), diary.lines());
    }
}
