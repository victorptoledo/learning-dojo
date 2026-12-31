package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Map;
import org.junit.jupiter.api.Test;

class MessagesTest {
    @Test
    void a_type_that_the_app_knows() {
        Map<String, Object> body = Map.of("type", "https://bank.example/problems/no-funds", "title", "Insufficient funds", "missing", 30);
        assertEquals("You need 30 more euros.", Messages.of(409, "application/problem+json", body).text());
    }
}
