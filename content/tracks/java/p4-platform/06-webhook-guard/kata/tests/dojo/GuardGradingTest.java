package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.List;
import org.junit.jupiter.api.Test;

class GuardGradingTest {
    static final String A = "a".repeat(64);
    static final String B = "0123456789abcdef".repeat(4);
    static final long T = 1_700_000_000L;
    static final String EVENT = "{\"id\":\"evt_1\"}";
    static final String EVENT_SIG = "c89214b5b5da833daed6f0b8c5bb6bd58cea9022bd80ccc78230f3942d632925";

    static WebhookVerifier verifierAt(long nowSeconds) {
        Clock clock = Clock.fixed(Instant.ofEpochSecond(nowSeconds), ZoneOffset.UTC);
        return new WebhookVerifier("whsec_test".getBytes(StandardCharsets.UTF_8), clock, Duration.ofMinutes(5));
    }

    @Test
    void parses_timestamp_and_every_v1_signature_in_order() {
        assertEquals(new SignatureHeader(T, List.of(A, B)), SignatureHeader.parse("t=1700000000,v1=" + A + ",v1=" + B));
        assertEquals(new SignatureHeader(T, List.of(B)), SignatureHeader.parse("v1=" + B + ",t=1700000000"));
    }

    @Test
    void tolerates_spaces_and_ignores_other_schemes() {
        assertEquals(new SignatureHeader(T, List.of(A)), SignatureHeader.parse(" t=1700000000 , v0=legacy123, v1=" + A + " "));
    }

    @Test
    void rejects_malformed_headers() {
        for (String bad : new String[] {
            "", "t=1700000000", "v1=" + A, "t=abc,v1=" + A, "t=1,t=2,v1=" + A, "t=1700000000,v1=" + A.toUpperCase(),
            "t=1700000000,v1=" + A.substring(1), "t=1700000000,,v1=" + A, "t=1700000000;v1=" + A, "t=1700000000,v1=" + A + "=x"
        }) {
            assertThrows(IllegalArgumentException.class, () -> SignatureHeader.parse(bad), "should reject: " + bad);
        }
        assertThrows(IllegalArgumentException.class, () -> SignatureHeader.parse(null));
    }

    @Test
    void sha256_is_hex_of_the_utf8_bytes() {
        assertEquals("e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", Digests.sha256Hex(""));
        assertEquals("850f7dc43910ff890f8879c0ed26fe697c93a067ad93a7d50f466a7028a9bf4e", Digests.sha256Hex("café"));
    }

    @Test
    void signs_timestamp_dot_payload_with_hmac_sha256() {
        assertEquals(EVENT_SIG, verifierAt(T).sign(T, EVENT));
        assertEquals("36614fb9fc87cefd19ead504f4249acca88bdfae659245b199ed52bca06bf667", verifierAt(T).sign(T, "café"));
    }

    @Test
    void the_secret_is_copied() {
        byte[] secret = "whsec_test".getBytes(StandardCharsets.UTF_8);
        WebhookVerifier verifier = new WebhookVerifier(secret, Clock.systemUTC(), Duration.ofMinutes(5));
        secret[0] = 'X';
        assertEquals(EVENT_SIG, verifier.sign(T, EVENT));
    }

    @Test
    void verifies_a_good_signature_among_several() {
        assertEquals(Verdict.VALID, verifierAt(T + 10).verify(EVENT, "t=" + T + ",v1=" + A + ",v1=" + EVENT_SIG));
    }

    @Test
    void detects_forgeries() {
        assertEquals(Verdict.FORGED, verifierAt(T).verify(EVENT, "t=" + T + ",v1=" + A));
        assertEquals(Verdict.FORGED, verifierAt(T).verify(EVENT.replace('1', '2'), "t=" + T + ",v1=" + EVENT_SIG));
    }

    @Test
    void stale_means_more_than_the_tolerance_either_way() {
        String header = "t=" + T + ",v1=" + EVENT_SIG;
        assertEquals(Verdict.VALID, verifierAt(T + 300).verify(EVENT, header));
        assertEquals(Verdict.STALE, verifierAt(T + 301).verify(EVENT, header));
        assertEquals(Verdict.VALID, verifierAt(T - 300).verify(EVENT, header));
        assertEquals(Verdict.STALE, verifierAt(T - 301).verify(EVENT, header));
        assertEquals(Verdict.STALE, verifierAt(T + 3600).verify(EVENT, "t=" + T + ",v1=" + A));
    }

    @Test
    void malformed_comes_first() {
        assertEquals(Verdict.MALFORMED, verifierAt(T).verify(EVENT, "t=" + T + ",v1=nothex"));
        assertEquals(Verdict.MALFORMED, verifierAt(T).verify(EVENT, null));
    }
}
