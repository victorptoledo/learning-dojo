package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class SettingsTest {
    @Test
    void draws_a_banner() {
        assertEquals("=== db ===", Settings.banner("db", 10));
    }
}
