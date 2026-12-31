package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Map;
import org.junit.jupiter.api.Test;

class ConfigTest {
    @Test
    void the_service_wins_over_the_common_file() {
        var server = new ConfigServer(Map.of("application", Map.of("log", "info", "region", "eu"), "billing", Map.of("log", "debug")));
        assertEquals(Map.of("log", "debug", "region", "eu"), server.settings("billing", null));
    }
}
