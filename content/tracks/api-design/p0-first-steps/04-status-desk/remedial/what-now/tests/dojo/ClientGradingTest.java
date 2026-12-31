package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Map;
import org.junit.jupiter.api.Test;

class ClientGradingTest {
    static void next(String expected, String method, int status, String... headers) {
        Map<String, String> map = headers.length == 0 ? Map.of() : Map.of(headers[0], headers[1]);
        Action action = Client.next(method, status, map);
        assertEquals(expected, (action.kind() + " " + action.detail()).strip(), method + " " + status);
    }

    @Test
    void all_is_well() {
        for (int status : new int[] {200, 202, 204, 206, 299}) {
            next("DONE", "GET", status, "Location", "/x");
        }
        next("DONE /x", "POST", 201, "location", "/x");
        next("DONE", "POST", 201);
        next("USE_COPY", "GET", 304);
    }

    @Test
    void redirects_and_their_methods() {
        next("FOLLOW DELETE /x", "DELETE", 307, "Location", "/x");
        next("FOLLOW POST /x", "POST", 308, "LOCATION", "/x");
        next("FOLLOW GET /x", "POST", 301, "Location", "/x");
        next("FOLLOW GET /x", "POST", 302, "Location", "/x");
        next("FOLLOW PUT /x", "PUT", 302, "Location", "/x");
        next("FOLLOW GET /x", "PUT", 303, "Location", "/x");
        next("FOLLOW HEAD /x", "HEAD", 303, "Location", "/x");
        next("GIVE_UP", "GET", 302);
        next("GIVE_UP", "GET", 300, "Location", "/x");
    }

    @Test
    void the_server_said_not_now() {
        next("RETRY 30", "POST", 429, "Retry-After", "30");
        next("RETRY 0", "GET", 503, "retry-after", "0");
        next("RETRY 1", "POST", 503);
        next("RETRY 1", "GET", 429, "Retry-After", "Wed, 21 Oct 2030 07:28:00 GMT");
        next("RETRY 1", "GET", 429, "Retry-After", "-5");
    }

    @Test
    void nobody_knows_what_happened() {
        for (int status : new int[] {408, 500, 502, 504}) {
            for (String method : new String[] {"GET", "HEAD", "OPTIONS", "PUT", "DELETE"}) {
                next("RETRY 1", method, status, "Retry-After", "9");
            }
            next("ASK", "POST", status);
            next("ASK", "PATCH", status);
        }
    }

    @Test
    void trying_again_does_not_help() {
        next("LOG_IN", "GET", 401);
        for (int status : new int[] {400, 403, 404, 409, 410, 412, 422, 501, 505}) {
            next("GIVE_UP", "GET", status, "Retry-After", "5");
        }
    }
}
