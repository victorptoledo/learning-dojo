package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import org.junit.jupiter.api.Test;

class LimiterTest {
    @Test
    void the_third_request_is_too_much() {
        var limiter = new Limiter(2, Duration.ofSeconds(60), Clock.fixed(Instant.EPOCH, ZoneOffset.UTC));
        assertEquals("1", limiter.check("ada").headers().get("ratelimit-remaining"));
        assertEquals(200, limiter.check("ada").status());
        assertEquals(429, limiter.check("ada").status());
    }
}
