package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Arrays;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class MessagesGradingTest {
    static final String PROBLEM = "application/problem+json";
    static final String TYPES = "https://bank.example/problems/";

    static void text(String expected, int status, String contentType, Map<String, Object> body) {
        assertEquals(expected, Messages.of(status, contentType, body).text());
    }

    @Test
    void known_types_before_everything_else() {
        text("Your card is locked. Please call us.", 403, PROBLEM, Map.of("type", TYPES + "locked", "title", "Locked"));
        text("Your card is locked. Please call us.", 503, PROBLEM, Map.of("type", TYPES + "locked"));
        text("There is not enough money.", 409, PROBLEM, Map.of("type", TYPES + "no-funds", "missing", "thirty"));
        text("There is not enough money.", 409, PROBLEM, Map.of("type", TYPES + "no-funds"));
    }

    @Test
    void titles_of_unknown_types() {
        text("The transfer is too large", 422, PROBLEM, Map.of("type", TYPES + "new-thing", "title", "The transfer is too large"));
        text("Out of stock", 409, "Application/Problem+JSON; charset=utf-8", Map.of("title", "Out of stock"));
        text("Please check your input.", 422, PROBLEM, Map.of("title", " "));
        text("Please check your input.", 422, PROBLEM, Map.of("title", 7));
        text("Something went wrong on our side.", 500, PROBLEM, Map.of("title", "NullPointerException in Transfer.java"));
    }

    @Test
    void only_problems_are_read() {
        text("That did not work.", 409, "application/json", Map.of("title", "x"));
        text("That did not work.", 409, null, Map.of("title", "x"));
        text("That did not work.", 409, PROBLEM, null);
        text("That did not work.", 409, "text/html", Map.of("type", TYPES + "locked"));
        assertEquals(Map.of(), Messages.of(422, "text/html", Map.of("errors", List.of(Map.of("pointer", "#/a", "detail", "b")))).fields());
    }

    @Test
    void every_status_has_a_sentence() {
        text("Please check your input.", 400, null, null);
        text("Please log in again.", 401, null, null);
        text("You are not allowed to do that.", 403, null, null);
        text("We could not find that.", 404, null, null);
        text("Too fast! Please wait a moment.", 429, null, null);
        text("Something went wrong on our side.", 503, null, null);
        text("That did not work.", 418, null, null);
    }

    @Test
    void the_fields_of_a_form() {
        var errors = List.of(Map.of("pointer", "#/iban", "detail", "is too short"), Map.of("pointer", "#/address/city", "detail", "is missing"),
                Map.of("pointer", "#/iban", "detail", "is wrong"));
        var message = Messages.of(422, PROBLEM, Map.of("title", "Not valid", "errors", errors));
        assertEquals("Not valid", message.text());
        assertEquals(Map.of("iban", "is too short", "address.city", "is missing"), message.fields());
        assertEquals("address.city", message.fields().firstKey());
    }

    @Test
    void a_server_can_be_wrong() {
        var errors = Arrays.asList(null, "iban", Map.of("pointer", 5, "detail", "x"), Map.of("detail", "x"), Map.of("pointer", "#/a"),
                Map.of("pointer", "/b", "detail", "x"), Map.of("pointer", "#/c", "detail", "ok"));
        assertEquals(Map.of("c", "ok"), Messages.of(422, PROBLEM, Map.of("errors", errors)).fields());
        assertEquals(Map.of(), Messages.of(422, PROBLEM, Map.of("errors", "none")).fields());
    }
}
