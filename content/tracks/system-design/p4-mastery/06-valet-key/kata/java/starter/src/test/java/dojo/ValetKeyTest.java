package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import org.junit.jupiter.api.Test;

class ValetKeyTest {
    static final byte[] SECRET = "0123456789abcdef0123456789abcdef".getBytes(StandardCharsets.US_ASCII);

    @Test
    void a_tampered_size_limit_is_caught() {
        ValetKeys keys = new ValetKeys(SECRET, Clock.fixed(Instant.parse("2026-12-18T10:00:00Z"), ZoneOffset.UTC));
        String url = keys.issue("uploads/cat.jpg", Permission.WRITE, Duration.ofMinutes(10), 1_000_000);
        assertEquals(Check.OK, keys.verify(url, Permission.WRITE, 500_000));
        assertEquals(Check.BAD_SIGNATURE, keys.verify(url.replace("max=1000000", "max=9000000000"), Permission.WRITE, 5_000_000));
    }

    @Test
    void a_large_payload_travels_as_a_claim() {
        InMemoryBlobStore store = new InMemoryBlobStore();
        ClaimCheck claims = new ClaimCheck(store, 16);
        byte[] big = "a payload that is longer than sixteen bytes".getBytes(StandardCharsets.UTF_8);
        Envelope envelope = claims.wrap(big);
        assertTrue(envelope.isClaim());
        assertArrayEquals(big, claims.unwrap(envelope));
    }
}
