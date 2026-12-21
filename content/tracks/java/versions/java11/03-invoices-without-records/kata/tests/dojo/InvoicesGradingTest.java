package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.lang.reflect.Modifier;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class InvoicesGradingTest {
    private static Money eur(long cents) {
        return new Money(cents, "EUR");
    }

    @Test
    void money_is_a_value() {
        assertEquals(eur(1250), eur(1250));
        assertEquals(eur(1250).hashCode(), eur(1250).hashCode());
        assertNotEquals(eur(1250), eur(1251));
        assertNotEquals(eur(1250), new Money(1250, "USD"));
        assertNotEquals(eur(1250), "Money[cents=1250, currency=EUR]");
        assertNotEquals(eur(1250), null);
        Set<Money> set = new HashSet<>(List.of(eur(1), eur(1), eur(2)));
        assertEquals(2, set.size());
        assertEquals("Money[cents=1250, currency=EUR]", eur(1250).toString());
        assertEquals(-305, eur(-305).cents());
        assertEquals("EUR", eur(0).currency());
    }

    @Test
    void money_is_a_final_class_with_final_fields_not_a_record() {
        assertTrue(Modifier.isFinal(Money.class.getModifiers()));
        assertTrue(!Money.class.isRecord(), "Java 11 has no records");
        for (var field : Money.class.getDeclaredFields()) {
            assertTrue(Modifier.isFinal(field.getModifiers()), field.getName() + " should be final");
            assertTrue(Modifier.isPrivate(field.getModifiers()), field.getName() + " should be private");
        }
    }

    @Test
    void money_checks_the_currency() {
        assertThrows(NullPointerException.class, () -> new Money(1, null));
        assertThrows(IllegalArgumentException.class, () -> new Money(1, "eur"));
        assertThrows(IllegalArgumentException.class, () -> new Money(1, "EURO"));
        assertThrows(IllegalArgumentException.class, () -> new Money(1, ""));
    }

    @Test
    void plus_needs_the_same_currency() {
        assertEquals(eur(945), eur(1250).plus(eur(-305)));
        assertThrows(IllegalArgumentException.class, () -> eur(1).plus(new Money(1, "USD")));
    }

    @Test
    void labels_every_status() {
        assertEquals("Draft", Invoices.label(Status.DRAFT));
        assertEquals("Sent, awaiting payment", Invoices.label(Status.SENT));
        assertEquals("Paid", Invoices.label(Status.PAID));
        assertEquals("Void", Invoices.label(Status.VOID));
    }

    @Test
    void totals() {
        assertEquals(eur(945), Invoices.total(List.of(eur(1250), eur(-305))));
        assertEquals(eur(7), Invoices.total(List.of(eur(7))));
        assertThrows(IllegalArgumentException.class, () -> Invoices.total(List.of()));
        assertThrows(IllegalArgumentException.class,
                () -> Invoices.total(List.of(eur(1), new Money(2, "USD"))));
    }

    @Test
    void renders_an_invoice() {
        String expected = "Invoice for ACME\n"
                + "Status: Sent, awaiting payment\n"
                + "  1. 12.50 EUR\n"
                + "  2. -3.05 EUR\n"
                + "Total: 9.45 EUR\n";
        assertEquals(expected, Invoices.render("ACME", List.of(eur(1250), eur(-305)), Status.SENT));
    }

    @Test
    void renders_small_and_negative_totals() {
        String text = Invoices.render("Bo", List.of(eur(5), eur(-100)), Status.VOID);
        assertEquals("Invoice for Bo\nStatus: Void\n  1. 0.05 EUR\n  2. -1.00 EUR\nTotal: -0.95 EUR\n", text);
    }
}
