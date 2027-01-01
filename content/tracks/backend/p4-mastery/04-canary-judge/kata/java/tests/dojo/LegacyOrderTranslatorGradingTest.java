package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.HashMap;
import java.util.Map;
import org.junit.jupiter.api.Test;

class LegacyOrderTranslatorGradingTest {
    static Map<String, String> legacy(String status, String amount) {
        Map<String, String> record = new HashMap<>();
        record.put("ORD_ID", "  B-7 ");
        record.put("CUST_NM", "Umbrella Corp       ");
        record.put("STAT_CD", status);
        record.put("AMT", amount);
        return record;
    }

    static void assertRejected(Map<String, String> record, String field) {
        LegacyDataException e = assertThrows(LegacyDataException.class, () -> LegacyOrderTranslator.translate(record));
        assertTrue(e.getMessage().contains(field), "the error should name " + field + ": " + e.getMessage());
    }

    @Test
    void every_status_code_has_a_meaning() {
        assertEquals(OrderStatus.OPEN, LegacyOrderTranslator.translate(legacy("A", "000000100")).status());
        assertEquals(OrderStatus.CLOSED, LegacyOrderTranslator.translate(legacy("C", "000000100")).status());
        assertEquals(OrderStatus.CANCELLED, LegacyOrderTranslator.translate(legacy("X", "000000100")).status());
        assertRejected(legacy("Z", "000000100"), "STAT_CD");
    }

    @Test
    void amounts_are_nine_digits_of_cents_with_a_trailing_minus_for_refunds() {
        assertEquals(new Order("B-7", "Umbrella Corp", OrderStatus.OPEN, 500),
                LegacyOrderTranslator.translate(legacy("A", "000000500")));
        assertEquals(-500, LegacyOrderTranslator.translate(legacy("C", "000000500-")).totalCents());
        assertEquals(0, LegacyOrderTranslator.translate(legacy("C", "000000000")).totalCents());
        assertRejected(legacy("A", "12.50"), "AMT");
        assertRejected(legacy("A", "-000000500"), "AMT");
        assertRejected(legacy("A", "00000050"), "AMT");
    }

    @Test
    void a_missing_or_blank_field_is_named() {
        for (String field : new String[] {"ORD_ID", "CUST_NM", "STAT_CD", "AMT"}) {
            Map<String, String> record = legacy("A", "000000100");
            record.remove(field);
            assertRejected(record, field);
        }
        Map<String, String> blank = legacy("A", "000000100");
        blank.put("CUST_NM", "      ");
        assertRejected(blank, "CUST_NM");
    }
}
