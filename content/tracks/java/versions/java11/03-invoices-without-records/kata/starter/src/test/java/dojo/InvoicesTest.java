package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class InvoicesTest {
    @Test
    void labels_a_sent_invoice() {
        assertEquals("Sent, awaiting payment", Invoices.label(Status.SENT));
    }
}
