package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import org.junit.jupiter.api.Test;

class ParkingGradingTest {
    static final Instant IN = Instant.parse("2030-05-01T10:00:00Z");
    final ParkingExit exit = new ParkingExit(zone -> new Rate(250, 1800));

    void costs(long cents, Duration stay) {
        assertEquals(cents, exit.fee("A", IN, IN.plus(stay)), "for " + stay);
    }

    @Test
    void the_first_quarter_is_free() {
        costs(0, Duration.ZERO);
        costs(0, Duration.ofMinutes(15));
        costs(250, Duration.ofMinutes(15).plusSeconds(1));
        assertThrows(IllegalArgumentException.class, () -> exit.fee("A", IN, IN.minusSeconds(1)));
    }

    @Test
    void every_started_hour_counts() {
        costs(250, Duration.ofHours(1));
        costs(500, Duration.ofHours(1).plusSeconds(1));
        costs(1750, Duration.ofHours(7));
        costs(1800, Duration.ofHours(7).plusSeconds(1));
        costs(1800, Duration.ofHours(23));
    }

    @Test
    void more_than_a_day() {
        costs(1800, Duration.ofHours(24));
        costs(2050, Duration.ofHours(24).plusSeconds(1));
        costs(3600, Duration.ofHours(40));
        costs(2 * 1800 + 500, Duration.ofHours(50));
    }

    @Test
    void the_adapter_translates() {
        String[] asked = new String[1];
        Prices prices = new OldPrices(request -> {
            asked[0] = request;
            return "RATE|0250|EUR|MAX0018";
        });
        assertEquals(new Rate(250, 1800), prices.rateOf("B2"));
        assertEquals("ZONE=B2", asked[0]);
        assertEquals(new Rate(100, 2400), new OldPrices(request -> "RATE|0100|EUR|MAX0000").rateOf("C"));
    }

    @Test
    void the_adapter_turns_answers_into_exceptions() {
        assertEquals("X", assertThrows(UnknownZoneException.class, () -> new OldPrices(request -> "ERR|404").rateOf("X")).getMessage());
        for (String answer : List.of("ERR|500", "", "RATE|0250|USD|MAX0018", "RATE|abc|EUR|MAX0018")) {
            var e = assertThrows(IllegalStateException.class, () -> new OldPrices(request -> answer).rateOf("X"));
            assertTrue(e.getMessage().contains(answer));
        }
    }

    @Test
    void the_rules_do_not_know_the_old_system() throws Exception {
        costs(250, Duration.ofHours(1));
        String code = Files.readString(Path.of("src/main/java/dojo/ParkingExit.java"));
        for (String detail : List.of("OldPrice", "split", "\"RATE", "ERR", "Pattern")) {
            assertFalse(code.contains(detail), "ParkingExit still says " + detail);
        }
    }
}
