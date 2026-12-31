package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Clock;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class BirthdayMailGradingTest {
    static final Person LEO = new Person("Leo", "leo@x", LocalDate.of(2000, 2, 29));
    static final Person MIA = new Person("Mia", "mia@x", LocalDate.of(1999, 2, 28));
    static final Person TOM = new Person("Tom", "tom@x", LocalDate.of(1980, 3, 1));

    static List<String> sentOn(String moment, ZoneId zone) {
        List<String> sent = new ArrayList<>();
        int count = new BirthdayMail(() -> List.of(TOM, LEO, MIA), Clock.fixed(Instant.parse(moment), zone),
                (to, text) -> sent.add(to + " " + text)).send();
        assertEquals(sent.size(), count);
        return sent;
    }

    @Test
    void a_short_year_and_a_leap_year() {
        assertEquals(List.of("leo@x Happy birthday, Leo! You are 27 today.", "mia@x Happy birthday, Mia! You are 28 today."),
                sentOn("2027-02-28T12:00:00Z", ZoneOffset.UTC));
        assertEquals(List.of("mia@x Happy birthday, Mia! You are 29 today."), sentOn("2028-02-28T12:00:00Z", ZoneOffset.UTC));
        assertEquals(List.of("leo@x Happy birthday, Leo! You are 28 today."), sentOn("2028-02-29T12:00:00Z", ZoneOffset.UTC));
    }

    @Test
    void a_day_without_birthdays() {
        assertEquals(List.of(), sentOn("2027-07-01T12:00:00Z", ZoneOffset.UTC));
        assertEquals(List.of("tom@x Happy birthday, Tom! You are 47 today."), sentOn("2027-03-01T12:00:00Z", ZoneOffset.UTC));
    }

    @Test
    void the_clock_knows_the_time_zone() {
        assertEquals(1, sentOn("2027-03-02T01:00:00Z", ZoneId.of("America/Sao_Paulo")).size());
        assertEquals(0, sentOn("2027-03-02T01:00:00Z", ZoneOffset.UTC).size());
    }

    @Test
    void the_words_live_in_their_own_class() {
        assertEquals("Happy birthday, Tom! You are 50 today.", Greeting.textFor(TOM, LocalDate.of(2030, 3, 1)));
    }

    @Test
    void the_sender_knows_no_details() throws Exception {
        sentOn("2027-07-01T12:00:00Z", ZoneOffset.UTC);
        String code = Files.readString(Path.of("src/main/java/dojo/BirthdayMail.java"));
        for (String detail : List.of("now()", "System.", "Happy", "LegacyBirthdayMail")) {
            assertFalse(code.contains(detail), "BirthdayMail still says " + detail);
        }
    }
}
