package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.Map;
import org.junit.jupiter.api.Test;

class TotpGradingTest {
    static class MovingClock extends Clock {
        Instant now = Instant.parse("2030-01-01T12:00:10Z");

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

    static final byte[] SECRET = "12345678901234567890".getBytes(StandardCharsets.US_ASCII);
    final MovingClock clock = new MovingClock();
    final Totp totp = new Totp(SECRET, clock);

    String codeAt(int secondsFromNow) {
        return Totp.code(SECRET, clock.now.plusSeconds(secondsFromNow));
    }

    @Test
    void the_examples_of_the_standard() {
        Map.of(59L, "287082", 1111111109L, "081804", 1111111111L, "050471", 1234567890L, "005924", 2000000000L, "279037", 20000000000L, "353130")
                .forEach((second, code) -> assertEquals(code, Totp.code(SECRET, Instant.ofEpochSecond(second))));
    }

    @Test
    void a_clock_that_is_a_little_wrong() {
        assertTrue(new Totp(SECRET, clock).check(codeAt(-30)));
        assertTrue(new Totp(SECRET, clock).check(codeAt(0)));
        assertTrue(new Totp(SECRET, clock).check(codeAt(30)));
        assertFalse(new Totp(SECRET, clock).check(codeAt(-60)));
        assertFalse(new Totp(SECRET, clock).check(codeAt(60)));
    }

    @Test
    void every_code_works_once() {
        String code = codeAt(0);
        assertTrue(totp.check(code));
        assertFalse(totp.check(code));
        assertFalse(totp.check(codeAt(-30)), "an earlier code is used up too");
        assertTrue(totp.check(codeAt(30)));
        clock.now = clock.now.plusSeconds(30);
        assertFalse(totp.check(codeAt(0)));
        clock.now = clock.now.plusSeconds(30);
        assertTrue(totp.check(codeAt(0)));
    }

    @Test
    void a_wrong_code_uses_nothing_up() {
        String right = codeAt(0);
        for (int i = 0; i < 1_000; i++) {
            String guess = "%06d".formatted(i);
            if (!guess.equals(codeAt(-30)) && !guess.equals(right) && !guess.equals(codeAt(30))) {
                assertFalse(totp.check(guess));
            }
        }
        assertTrue(totp.check(right));
    }

    @Test
    void what_people_type() {
        String code = codeAt(0);
        for (String text : new String[] {null, "", "12345", code + "0", code.substring(1), "abcdef", "٤٩٢٠٣٩", "-" + code.substring(1)}) {
            assertFalse(totp.check(text), "" + text);
        }
        assertTrue(totp.check(" " + code.substring(0, 3) + " " + code.substring(3) + " "));
    }
}
