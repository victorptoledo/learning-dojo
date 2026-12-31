package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Map;
import org.junit.jupiter.api.Test;

class OutboxTest {
    @Test
    void settings_have_defaults() {
        assertEquals(new Settings(8080, "plain", "abc"), Settings.fromEnv(Map.of("TOKEN", "abc")));
    }

    @Test
    void a_loud_text() {
        assertEquals("TEA IS READY!", Styles.named("loud").apply("Tea is ready"));
    }
}
