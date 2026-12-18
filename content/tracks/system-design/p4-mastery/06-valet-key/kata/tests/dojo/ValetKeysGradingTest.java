package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.HexFormat;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import org.junit.jupiter.api.Test;

class ValetKeysGradingTest {
    static final byte[] SECRET = "0123456789abcdef0123456789abcdef".getBytes(StandardCharsets.US_ASCII);
    static final Instant NOW = Instant.parse("2026-12-18T10:00:00Z");

    final MutableClock clock = new MutableClock(NOW);
    final ValetKeys keys = new ValetKeys(SECRET, clock);

    @Test
    void the_url_has_the_documented_shape_and_signature() throws Exception {
        String url = keys.issue("photos/2026/a.jpg", Permission.READ, Duration.ofMinutes(5), 2_048);
        long exp = NOW.plus(Duration.ofMinutes(5)).getEpochSecond();
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(SECRET, "HmacSHA256"));
        String sig = HexFormat.of().formatHex(mac.doFinal(("photos/2026/a.jpg\nread\n" + exp + "\n2048").getBytes(StandardCharsets.UTF_8)));
        assertEquals("/objects/photos/2026/a.jpg?perm=read&exp=" + exp + "&max=2048&sig=" + sig, url);
    }

    @Test
    void any_change_to_the_signed_fields_breaks_the_signature() {
        String url = keys.issue("uploads/cat.jpg", Permission.READ, Duration.ofMinutes(10), 1_000);
        assertEquals(Check.OK, keys.verify(url, Permission.READ, 0));
        assertEquals(Check.BAD_SIGNATURE, keys.verify(url.replace("uploads/cat.jpg", "uploads/dog.jpg"), Permission.READ, 0));
        assertEquals(Check.BAD_SIGNATURE, keys.verify(url.replace("perm=read", "perm=write"), Permission.WRITE, 0));
        String later = url.replaceFirst("exp=(\\d+)", "exp=" + (NOW.getEpochSecond() + 86_400));
        assertEquals(Check.BAD_SIGNATURE, keys.verify(later, Permission.READ, 0));
        ValetKeys otherSecret = new ValetKeys("ffffffffffffffffffffffffffffffff".getBytes(StandardCharsets.US_ASCII), clock);
        assertEquals(Check.BAD_SIGNATURE, otherSecret.verify(url, Permission.READ, 0));
    }

    @Test
    void the_key_expires_at_its_second() {
        String url = keys.issue("a.txt", Permission.READ, Duration.ofSeconds(30), 10);
        clock.advance(Duration.ofSeconds(29));
        assertEquals(Check.OK, keys.verify(url, Permission.READ, 1));
        clock.advance(Duration.ofSeconds(1));
        assertEquals(Check.EXPIRED, keys.verify(url, Permission.READ, 1));
    }

    @Test
    void permission_and_size_are_enforced_after_the_signature_and_expiry() {
        String url = keys.issue("in/report.pdf", Permission.WRITE, Duration.ofMinutes(1), 100);
        assertEquals(Check.WRONG_PERMISSION, keys.verify(url, Permission.READ, 0));
        assertEquals(Check.OK, keys.verify(url, Permission.WRITE, 100));
        assertEquals(Check.TOO_LARGE, keys.verify(url, Permission.WRITE, 101));
        clock.advance(Duration.ofMinutes(2));
        assertEquals(Check.EXPIRED, keys.verify(url, Permission.READ, 101));
    }

    @Test
    void urls_that_do_not_parse_are_malformed() {
        String url = keys.issue("a.txt", Permission.READ, Duration.ofMinutes(1), 10);
        assertEquals(Check.MALFORMED, keys.verify("/files/a.txt" + url.substring(url.indexOf('?')), Permission.READ, 0));
        assertEquals(Check.MALFORMED, keys.verify(url.substring(0, url.indexOf('?')), Permission.READ, 0));
        assertEquals(Check.MALFORMED, keys.verify(url.replace("&max=10", ""), Permission.READ, 0));
        assertEquals(Check.MALFORMED, keys.verify(url + "&max=10", Permission.READ, 0));
        assertEquals(Check.MALFORMED, keys.verify(url + "&debug=1", Permission.READ, 0));
        assertEquals(Check.MALFORMED, keys.verify(url.replace("max=10", "max=ten"), Permission.READ, 0));
        assertEquals(Check.MALFORMED, keys.verify(url.replace("perm=read", "perm=admin"), Permission.READ, 0));
        assertEquals(Check.MALFORMED, keys.verify(url.replace("/objects/a.txt", "/objects/../etc/passwd"), Permission.READ, 0));
    }

    @Test
    void issue_refuses_wide_or_long_lived_keys() {
        assertThrows(IllegalArgumentException.class, () -> keys.issue("a.txt", Permission.READ, Duration.ofHours(2), 10));
        assertThrows(IllegalArgumentException.class, () -> keys.issue("a.txt", Permission.READ, Duration.ZERO, 10));
        assertThrows(IllegalArgumentException.class, () -> keys.issue("a.txt", Permission.READ, Duration.ofMinutes(1), 0));
        for (String bad : new String[] {"", "../secret", "a/../b", "/abs", "a//b", "a b", "a?b", "a&sig=x"}) {
            assertThrows(IllegalArgumentException.class, () -> keys.issue(bad, Permission.READ, Duration.ofMinutes(1), 10), bad);
        }
        assertTrue(keys.issue("a.txt", Permission.READ, ValetKeys.MAX_TTL, 10).startsWith("/objects/a.txt?"));
    }

    @Test
    void the_secret_must_be_long_and_is_copied() {
        assertThrows(IllegalArgumentException.class, () -> new ValetKeys(new byte[31], clock));
        byte[] secret = SECRET.clone();
        ValetKeys own = new ValetKeys(secret, clock);
        String url = own.issue("a.txt", Permission.READ, Duration.ofMinutes(1), 10);
        secret[0] = 'X';
        assertEquals(Check.OK, own.verify(url, Permission.READ, 0));
    }
}
