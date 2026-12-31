package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.LocalDateTime;
import java.time.ZoneId;
import org.junit.jupiter.api.Test;

class FlightsTest {
    @Test
    void a_flight_to_another_zone() {
        var flight = new Flight("TP87", ZoneId.of("Europe/Lisbon"), LocalDateTime.parse("2026-07-01T10:15"),
                ZoneId.of("America/Sao_Paulo"), LocalDateTime.parse("2026-07-01T16:30"));
        assertEquals(10 * 60 + 15, Flights.minutes(flight));
    }
}
