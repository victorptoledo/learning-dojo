package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.LocalDate;
import java.util.List;
import org.junit.jupiter.api.Test;

class TripTest {
    @Test
    void one_trip() {
        LocalDate day = LocalDate.of(2030, 5, 1);
        Trip trip = Trip.builder("Lisbon", "Porto").on(day).stop("Coimbra").build();
        assertEquals(new Trip("Lisbon", "Porto", day, List.of("Coimbra"), 1), trip);
    }
}
