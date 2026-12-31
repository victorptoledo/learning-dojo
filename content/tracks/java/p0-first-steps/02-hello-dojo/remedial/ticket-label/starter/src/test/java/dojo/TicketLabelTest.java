package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class TicketLabelTest {
    @Test
    void prints_a_label() {
        assertEquals("HAMLET - seat 007", TicketLabel.label("Hamlet", 7));
    }
}
