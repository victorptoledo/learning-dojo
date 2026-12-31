package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class WelcomeTest {
    @Test
    void the_same_as_before() {
        assertEquals(LegacyWelcome.getInstance().greet("Ada", 9), Welcome.text("Ada", 9));
    }
}
