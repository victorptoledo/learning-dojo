package dojo.lifecycle;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class Stage3DeprecationTest {

    static final String OLD = "GET /v1/orders";
    static final Instant ANNOUNCED = Instant.parse("2026-03-01T00:00:00Z");
    static final Instant SUNSET = Instant.parse("2026-09-01T00:00:00Z");

    private final Deprecations d = new Deprecations();

    private void deprecate() {
        d.deprecate(OLD, ANNOUNCED, SUNSET, "https://developer.example/migrate-orders");
    }

    @Test
    void headersAnnounceIt() {
        assertEquals(Map.of(), d.headers(OLD));
        deprecate();
        assertEquals(Map.of(
                "Deprecation", "@1772323200",
                "Sunset", "Tue, 1 Sep 2026 00:00:00 GMT",
                "Link", "<https://developer.example/migrate-orders>; rel=\"deprecation\""), d.headers(OLD));
        assertEquals(List.of("Deprecation", "Sunset", "Link"), List.copyOf(d.headers(OLD).keySet()));
    }

    @Test
    void theSunsetComesAfterTheDeprecation() {
        assertThrows(IllegalArgumentException.class, () -> d.deprecate(OLD, SUNSET, ANNOUNCED, "x"));
    }

    @Test
    void goneAtTheSunset() {
        deprecate();
        assertEquals(200, d.respond("app", OLD, SUNSET.minusSeconds(1)));
        assertEquals(410, d.respond("app", OLD, SUNSET));
        assertEquals(200, d.respond("app", "GET /v2/orders", SUNSET));
    }

    @Test
    void brownoutsWarnBeforeTheEnd() {
        assertThrows(IllegalStateException.class, () -> d.brownout(OLD, ANNOUNCED, Duration.ofHours(1)));
        deprecate();
        Instant start = Instant.parse("2026-08-01T10:00:00Z");
        d.brownout(OLD, start, Duration.ofMinutes(30));
        assertEquals(200, d.respond("app", OLD, start.minusSeconds(1)));
        assertEquals(410, d.respond("app", OLD, start));
        assertEquals(410, d.respond("app", OLD, start.plusSeconds(1799)));
        assertEquals(200, d.respond("app", OLD, start.plusSeconds(1800)));
    }

    @Test
    void whoStillCallsIt() {
        deprecate();
        d.respond("mobile-ios", OLD, Instant.parse("2026-05-01T00:00:00Z"));
        d.respond("partner-acme", OLD, Instant.parse("2026-08-20T00:00:00Z"));
        d.respond("mobile-android", OLD, Instant.parse("2026-08-25T00:00:00Z"));
        d.respond("mobile-android", "GET /v2/orders", Instant.parse("2026-08-26T00:00:00Z"));
        assertEquals(List.of("mobile-android", "partner-acme"), d.stillUsing(OLD, Instant.parse("2026-08-01T00:00:00Z")));
        assertEquals(List.of("mobile-android", "mobile-ios", "partner-acme"), d.stillUsing(OLD, ANNOUNCED));
    }

    @Test
    void readyToRemoveAfterAQuietPeriod() {
        assertFalse(d.readyToRemove(OLD, SUNSET, Duration.ofDays(30)));
        deprecate();
        d.respond("partner-acme", OLD, Instant.parse("2026-08-20T00:00:00Z"));
        assertFalse(d.readyToRemove(OLD, Instant.parse("2026-09-10T00:00:00Z"), Duration.ofDays(30)));
        assertTrue(d.readyToRemove(OLD, Instant.parse("2026-09-20T00:00:01Z"), Duration.ofDays(30)));
    }
}
