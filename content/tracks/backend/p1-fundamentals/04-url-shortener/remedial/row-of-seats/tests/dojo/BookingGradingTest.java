package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;
import java.util.List;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class BookingGradingTest {
    static final String URL = "jdbc:h2:mem:cinema";
    Connection connection;
    Booking booking;

    @BeforeEach
    void open() throws SQLException {
        connection = DriverManager.getConnection(URL);
        connection.createStatement().execute(
                "CREATE TABLE bookings (show_id INT NOT NULL, seat VARCHAR(5) NOT NULL, customer VARCHAR(50) NOT NULL, PRIMARY KEY (show_id, seat))");
        booking = new Booking(connection);
    }

    @AfterEach
    void close() throws SQLException {
        connection.createStatement().execute("SHUTDOWN");
    }

    @Test
    void a_failed_booking_leaves_nothing() throws SQLException {
        assertTrue(booking.book(1, "ada", List.of("C3")));
        assertFalse(booking.book(1, "bob", List.of("C1", "C2", "C3", "C4")));
        assertEquals("[C3]", booking.taken(1).toString());
        assertTrue(booking.book(2, "bob", List.of("C3")), "another show has the same seats");
        assertFalse(booking.book(1, "eve", List.of("D1", "D1")), "the same seat twice in one booking");
        assertEquals("[C3]", booking.taken(1).toString());
    }

    @Test
    void the_connection_is_as_before() throws SQLException {
        booking.book(1, "ada", List.of("A1"));
        assertTrue(connection.getAutoCommit());
        booking.book(1, "bob", List.of("A1"));
        assertTrue(connection.getAutoCommit());
        try (var other = DriverManager.getConnection(URL)) {
            assertEquals("[A1]", new Booking(other).taken(1).toString(), "the booking was not committed");
        }
    }

    @Test
    void other_errors_reach_the_caller() throws SQLException {
        assertThrows(SQLException.class, () -> booking.book(1, "ada", List.of("A1", "SEAT-WITH-A-LONG-NAME")));
        assertEquals("[]", booking.taken(1).toString());
        assertTrue(connection.getAutoCommit());
        assertThrows(IllegalArgumentException.class, () -> booking.book(1, "ada", List.of()));
    }

    @Test
    void canceling() throws SQLException {
        String odd = "o'neil' OR '1'='1";
        booking.book(1, "ada", List.of("A1", "A2"));
        booking.book(2, "ada", List.of("A1"));
        booking.book(1, odd, List.of("B1"));
        assertEquals(1, booking.cancel(1, odd));
        assertEquals(2, booking.cancel(1, "ada"));
        assertEquals(0, booking.cancel(1, "ada"));
        assertEquals("[A1]", booking.taken(2).toString());
    }

    @Test
    void the_best_show_first() throws SQLException {
        assertEquals("{}", booking.soldByShow().toString());
        booking.book(7, "ada", List.of("A1"));
        booking.book(3, "ada", List.of("A1"));
        booking.book(5, "ada", List.of("A1", "A2", "A3"));
        assertEquals("{5=3, 3=1, 7=1}", booking.soldByShow().toString());
        booking.book(1, "ada", List.of("B2", "A10", "A9"));
        assertEquals("[A10, A9, B2]", booking.taken(1).toString());
    }

    @Test
    void a_race_for_one_seat() throws Exception {
        AtomicInteger winners = new AtomicInteger();
        try (var threads = Executors.newFixedThreadPool(8)) {
            for (int t = 0; t < 8; t++) {
                String customer = "c" + t;
                threads.submit(() -> {
                    try (var own = DriverManager.getConnection(URL + ";LOCK_TIMEOUT=10000")) {
                        if (new Booking(own).book(9, customer, List.of("A1", "A2"))) {
                            winners.incrementAndGet();
                        }
                    }
                    return null;
                });
            }
        }
        assertEquals(1, winners.get());
        assertEquals("{9=2}", booking.soldByShow().toString());
    }
}
