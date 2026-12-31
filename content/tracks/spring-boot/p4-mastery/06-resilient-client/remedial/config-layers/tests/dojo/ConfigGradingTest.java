package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.Map;
import org.junit.jupiter.api.Test;

class ConfigGradingTest {
    static final ConfigServer SERVER = new ConfigServer(Map.of(
            "application", Map.of("a", "1", "b", "1", "c", "1", "d", "1"),
            "billing", Map.of("b", "2", "c", "2", "d", "2"),
            "application-prod", Map.of("c", "3", "d", "3"),
            "billing-prod", Map.of("d", "4"),
            "billing-test", Map.of("a", "wrong")));

    static Map<String, String> one(Map<String, String> settings) {
        return new ConfigServer(Map.of("application", settings)).settings("x", null);
    }

    @Test
    void four_files_in_the_right_order() {
        assertEquals(Map.of("a", "1", "b", "2", "c", "3", "d", "4"), SERVER.settings("billing", "prod"));
    }

    @Test
    void files_of_others_do_not_count() {
        assertEquals(Map.of("a", "1", "b", "2", "c", "2", "d", "2"), SERVER.settings("billing", null));
        assertEquals(Map.of("a", "1", "b", "1", "c", "3", "d", "3"), SERVER.settings("shipping", "prod"));
        assertEquals(Map.of("a", "1", "b", "2", "c", "2", "d", "2"), SERVER.settings("billing", "staging"));
        assertEquals(Map.of(), new ConfigServer(Map.of()).settings("billing", "prod"));
    }

    @Test
    void a_placeholder_sees_the_final_value() {
        var server = new ConfigServer(Map.of(
                "application", Map.of("db.url", "jdbc:${db.host}:${db.port:5432}/app", "db.host", "localhost"),
                "application-prod", Map.of("db.host", "${name}.db.internal"),
                "billing", Map.of("name", "billing")));
        assertEquals("jdbc:billing.db.internal:5432/app", server.settings("billing", "prod").get("db.url"));
        assertEquals("jdbc:localhost:5432/app", server.settings("billing", null).get("db.url"));
    }

    @Test
    void a_default_is_only_for_a_missing_setting() {
        assertEquals(Map.of("x", "[8080] []", "port", "8080"), one(Map.of("x", "[${port:9090}] [${gone:}]", "port", "8080")));
        assertEquals("http://localhost:80", one(Map.of("x", "${url:http://localhost:80}")).get("x"));
    }

    @Test
    void values_can_have_dollars_and_backslashes() {
        assertEquals("p$1\\n!", one(Map.of("x", "${secret}!", "secret", "p$1\\n")).get("x"));
    }

    @Test
    void a_missing_setting_is_named() {
        var e = assertThrows(IllegalArgumentException.class, () -> one(Map.of("x", "${db.pasword}")));
        assertTrue(e.getMessage().contains("db.pasword"), e.getMessage());
    }

    @Test
    void a_circle_is_found_but_using_a_value_twice_is_fine() {
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> {
            assertThrows(IllegalStateException.class, () -> one(Map.of("x", "${y}", "y", "a${x}")));
            assertThrows(IllegalStateException.class, () -> one(Map.of("x", "${x}")));
        });
        assertEquals("a-a", one(Map.of("x", "${y}-${y}", "y", "${z}", "z", "a")).get("x"));
    }
}
