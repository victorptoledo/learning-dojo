package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.sql.DriverManager;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class BookingTest {
    @Test
    void all_seats_or_none() throws Exception {
        try (var connection = DriverManager.getConnection("jdbc:h2:mem:")) {
            connection.createStatement().execute(
                    "CREATE TABLE bookings (show_id INT NOT NULL, seat VARCHAR(5) NOT NULL, customer VARCHAR(50) NOT NULL, PRIMARY KEY (show_id, seat))");
            var booking = new Booking(connection);
            assertTrue(booking.book(1, "ada", List.of("A1", "A2")));
            assertFalse(booking.book(1, "bob", List.of("A3", "A2")));
            assertEquals(Set.of("A1", "A2"), booking.taken(1));
        }
    }
}
