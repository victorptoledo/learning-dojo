package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class BirthdayMailTest {
    @Test
    void adas_birthday() {
        Clock clock = Clock.fixed(Instant.parse("2026-12-10T09:00:00Z"), ZoneOffset.UTC);
        List<String> sent = new ArrayList<>();
        People people = () -> List.of(new Person("Ada", "ada@dojo.example", LocalDate.of(1990, 12, 10)));
        assertEquals(1, new BirthdayMail(people, clock, (to, text) -> sent.add(to + ": " + text)).send());
        assertEquals(List.of("ada@dojo.example: Happy birthday, Ada! You are 36 today."), sent);
    }
}
