package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Instant;
import org.junit.jupiter.api.Test;

class ParkingTest {
    @Test
    void two_started_hours() {
        ParkingExit exit = new ParkingExit(zone -> new Rate(250, 1800));
        assertEquals(500, exit.fee("A", Instant.parse("2030-05-01T10:00:00Z"), Instant.parse("2030-05-01T11:05:00Z")));
    }
}
