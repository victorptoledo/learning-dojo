package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.time.Duration;
import org.junit.jupiter.api.Test;

class PagesTest {
    @Test
    void a_static_page_is_built_once() {
        var pages = new Pages(Clock.systemUTC());
        int[] built = {0};
        pages.page("/soup", Pages.Mode.STATIC, Duration.ZERO, user -> "soup " + ++built[0]);
        assertEquals(new Response(200, "soup 1", "public, max-age=0, s-maxage=31536000"), pages.get("/soup", null));
        assertEquals("soup 1", pages.get("/soup", null).html());
    }
}
