package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class PiiRedactorGradingTest {
    static final Map<String, PiiKind> CLASSES = Map.of(
            "email", PiiKind.EMAIL, "phone", PiiKind.PHONE, "name", PiiKind.NAME, "taxId", PiiKind.SECRET);

    static Map<String, Object> record() {
        Map<String, Object> record = new LinkedHashMap<>();
        record.put("id", 42);
        record.put("name", "Ana Souza");
        record.put("email", "ana.souza@example.com");
        record.put("phone", "+55 (11) 98765-4321");
        record.put("taxId", "123.456.789-09");
        record.put("plan", "pro");
        return record;
    }

    @Test
    void without_the_scope_fields_are_masked_and_secrets_removed() {
        Map<String, Object> expected = new LinkedHashMap<>();
        expected.put("id", 42);
        expected.put("name", "A.");
        expected.put("email", "a***@example.com");
        expected.put("phone", "***4321");
        expected.put("plan", "pro");
        assertEquals(expected, PiiRedactor.redact(record(), CLASSES, Set.of("orders:read")));
    }

    @Test
    void with_pii_read_everything_is_returned() {
        assertEquals(record(), PiiRedactor.redact(record(), CLASSES, Set.of("pii:read")));
    }

    @Test
    void the_input_is_never_changed_and_nulls_stay_null() {
        Map<String, Object> input = new HashMap<>(record());
        input.put("email", null);
        Map<String, Object> copy = new HashMap<>(input);
        Map<String, Object> out = PiiRedactor.redact(input, CLASSES, Set.of());
        assertEquals(copy, input);
        assertEquals(null, out.get("email"));
        assertEquals(true, out.containsKey("email"));
    }

    @Test
    void odd_values_are_fully_masked() {
        Map<String, Object> odd = new LinkedHashMap<>();
        odd.put("email", "not-an-email");
        odd.put("phone", "12");
        assertEquals(Map.of("email", "***", "phone", "***"), PiiRedactor.redact(odd, CLASSES, Set.of()));
    }
}
