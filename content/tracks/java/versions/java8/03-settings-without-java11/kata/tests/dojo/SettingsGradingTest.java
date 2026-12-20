package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class SettingsGradingTest {
    private static final String TEXT = """
            # database
            db.host = localhost
            db.port=5432

               # indented comment
            app.name =  Dojo = fun\s
            db.user = admin
            db.host = db.internal
            """;

    @Test
    void parses_in_first_seen_order_with_the_last_value() {
        Map<String, String> settings = Settings.parse(TEXT);
        assertEquals(List.of("db.host", "db.port", "app.name", "db.user"), List.copyOf(settings.keySet()));
        assertEquals("db.internal", settings.get("db.host"));
        assertEquals("Dojo = fun", settings.get("app.name"));
        assertEquals("5432", settings.get("db.port"));
    }

    @Test
    void handles_crlf_and_empty_values() {
        Map<String, String> settings = Settings.parse("a = 1\r\nb =\r\n\r\n");
        assertEquals(Map.of("a", "1", "b", ""), settings);
        assertTrue(Settings.parse("").isEmpty());
    }

    @Test
    void the_map_is_unmodifiable() {
        Map<String, String> settings = Settings.parse("a = 1");
        assertThrows(UnsupportedOperationException.class, () -> settings.put("b", "2"));
    }

    @Test
    void bad_lines_name_the_line_number() {
        IllegalArgumentException noEquals =
                assertThrows(IllegalArgumentException.class, () -> Settings.parse("a = 1\n\njust text\n"));
        assertTrue(noEquals.getMessage().contains("line 3"), noEquals.getMessage());
        IllegalArgumentException emptyKey =
                assertThrows(IllegalArgumentException.class, () -> Settings.parse(" = 5"));
        assertTrue(emptyKey.getMessage().contains("line 1"), emptyKey.getMessage());
    }

    @Test
    void get_returns_an_optional() {
        Map<String, String> settings = Settings.parse("a = 1");
        assertEquals(Optional.of("1"), Settings.get(settings, "a"));
        assertEquals(Optional.empty(), Settings.get(settings, "b"));
    }

    @Test
    void int_value_falls_back_to_the_default() {
        Map<String, String> settings = Settings.parse("port = 8080\nname = dojo\nneg = -3");
        assertEquals(8080, Settings.intValue(settings, "port", 1));
        assertEquals(-3, Settings.intValue(settings, "neg", 1));
        assertEquals(1, Settings.intValue(settings, "name", 1));
        assertEquals(7, Settings.intValue(settings, "missing", 7));
    }

    @Test
    void keys_with_prefix_are_sorted_and_unmodifiable() {
        Map<String, String> settings = Settings.parse(TEXT);
        List<String> keys = Settings.keysWithPrefix(settings, "db.");
        assertEquals(List.of("db.host", "db.port", "db.user"), keys);
        assertThrows(UnsupportedOperationException.class, () -> keys.add("x"));
        assertTrue(Settings.keysWithPrefix(settings, "zzz").isEmpty());
    }

    @Test
    void banners_are_centred() {
        assertEquals("=== db ===", Settings.banner("db", 10));
        assertEquals("== db ===", Settings.banner("db", 9));
        assertEquals("= db =", Settings.banner("db", 6));
        assertEquals("========  ========", Settings.banner("", 18));
        assertThrows(IllegalArgumentException.class, () -> Settings.banner("db", 5));
    }
}
