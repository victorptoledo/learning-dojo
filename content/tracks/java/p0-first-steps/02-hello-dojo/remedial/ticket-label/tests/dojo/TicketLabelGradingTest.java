package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class TicketLabelGradingTest {
    @Test
    void a_seat_has_at_least_three_digits() {
        assertEquals("seat 001", TicketLabel.seat(1));
        assertEquals("seat 042", TicketLabel.seat(42));
        assertEquals("seat 999", TicketLabel.seat(999));
        assertEquals("seat 1204", TicketLabel.seat(1204));
    }

    @Test
    void spaces_around_the_show_are_removed() {
        assertEquals("CATS - seat 010", TicketLabel.label("  Cats ", 10));
    }

    @Test
    void spaces_inside_the_show_stay() {
        assertEquals("THE LION KING - seat 010", TicketLabel.label("The Lion King", 10));
    }

    @Test
    void a_blank_show_is_free() {
        assertEquals("FREE SHOW - seat 003", TicketLabel.label("", 3));
        assertEquals("FREE SHOW - seat 003", TicketLabel.label("   ", 3));
    }

    @Test
    void a_missing_show_is_free() {
        assertEquals("FREE SHOW - seat 003", TicketLabel.label(null, 3));
    }
}
