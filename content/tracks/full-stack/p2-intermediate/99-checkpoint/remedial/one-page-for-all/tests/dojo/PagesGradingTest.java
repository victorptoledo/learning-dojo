package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.Pages.Mode;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZoneOffset;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class PagesGradingTest {
    static class MovingClock extends Clock {
        Instant now = Instant.parse("2030-01-01T00:00:00Z");

        @Override
        public Instant instant() {
            return now;
        }

        @Override
        public ZoneId getZone() {
            return ZoneOffset.UTC;
        }

        @Override
        public Clock withZone(ZoneId zone) {
            return this;
        }
    }

    static final String MINUTE = "public, max-age=0, s-maxage=60";
    final MovingClock clock = new MovingClock();
    final Pages pages = new Pages(clock);
    int built;
    boolean broken;

    String render(String user) {
        built++;
        if (broken) {
            throw new IllegalStateException("no database");
        }
        return "v" + built + " for " + user;
    }

    @BeforeEach
    void add() {
        pages.page("/static", Mode.STATIC, Duration.ofSeconds(1), this::render);
        pages.page("/prices", Mode.SHARED, Duration.ofSeconds(60), this::render);
        pages.page("/me", Mode.PERSONAL, Duration.ofSeconds(60), this::render);
    }

    void get(String path, String user, int status, String html, String cacheControl) {
        assertEquals(new Response(status, html, cacheControl), pages.get(path, user));
    }

    @Test
    void shared_pages_get_old() {
        get("/prices", null, 200, "v1 for null", MINUTE);
        clock.now = clock.now.plusSeconds(59);
        get("/prices", null, 200, "v1 for null", MINUTE);
        clock.now = clock.now.plusSeconds(1);
        get("/prices", null, 200, "v2 for null", MINUTE);
        clock.now = clock.now.plusSeconds(59);
        get("/prices", null, 200, "v2 for null", MINUTE);
    }

    @Test
    void static_pages_do_not() {
        get("/static", null, 200, "v1 for null", "public, max-age=0, s-maxage=31536000");
        clock.now = clock.now.plus(Duration.ofDays(4_000));
        get("/static", null, 200, "v1 for null", "public, max-age=0, s-maxage=31536000");
        pages.rebuild("/static");
        pages.rebuild("/nowhere");
        assertEquals("v2 for null", pages.get("/static", null).html());
    }

    @Test
    void a_user_never_reaches_a_shared_page() {
        get("/prices", "ada", 200, "v1 for null", MINUTE);
        assertEquals("v2 for null", pages.get("/static", "ada").html());
    }

    @Test
    void personal_pages_are_never_kept() {
        get("/me", "ada", 200, "v1 for ada", "private, no-store");
        get("/me", "bob", 200, "v2 for bob", "private, no-store");
        get("/me", "ada", 200, "v3 for ada", "private, no-store");
        get("/me", null, 401, "", "private, no-store");
        assertEquals(3, built);
    }

    @Test
    void an_old_page_is_better_than_an_error() {
        pages.get("/prices", null);
        clock.now = clock.now.plusSeconds(60);
        broken = true;
        get("/prices", null, 200, "v1 for null", "no-store");
        get("/prices", null, 200, "v1 for null", "no-store");
        assertEquals(3, built, "it must try again at every visit");
        broken = false;
        get("/prices", null, 200, "v4 for null", MINUTE);
        broken = true;
        pages.rebuild("/prices");
        get("/prices", null, 500, "", "no-store");
    }

    @Test
    void errors_without_an_old_page() {
        broken = true;
        get("/static", null, 500, "", "no-store");
        get("/me", "ada", 500, "", "no-store");
        get("/nowhere", "ada", 404, "", "no-store");
        broken = false;
        assertEquals("v3 for null", pages.get("/static", null).html());
    }
}
