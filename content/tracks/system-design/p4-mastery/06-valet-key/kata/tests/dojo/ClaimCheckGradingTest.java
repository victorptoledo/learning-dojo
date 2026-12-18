package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HexFormat;
import org.junit.jupiter.api.Test;

class ClaimCheckGradingTest {
    final InMemoryBlobStore store = new InMemoryBlobStore();
    final ClaimCheck claims = new ClaimCheck(store, 8);

    static byte[] bytes(String s) {
        return s.getBytes(StandardCharsets.UTF_8);
    }

    @Test
    void up_to_the_limit_the_payload_travels_inline_and_the_store_is_not_touched() {
        Envelope envelope = claims.wrap(bytes("12345678"));
        assertFalse(envelope.isClaim());
        assertNull(envelope.claim());
        assertArrayEquals(bytes("12345678"), claims.unwrap(envelope));
        assertEquals(0, store.puts());
    }

    @Test
    void the_claim_is_the_content_hash() throws Exception {
        byte[] payload = bytes("123456789");
        Envelope envelope = claims.wrap(payload);
        String hash = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(payload));
        assertEquals("sha256:" + hash, envelope.claim());
        assertNull(envelope.inline());
        assertArrayEquals(payload, claims.unwrap(envelope));
    }

    @Test
    void the_same_payload_is_stored_once() {
        Envelope first = claims.wrap(bytes("a large payload"));
        Envelope second = claims.wrap(bytes("a large payload"));
        assertEquals(first.claim(), second.claim());
        assertEquals(1, store.puts());
        claims.wrap(bytes("another large payload"));
        assertEquals(2, store.puts());
    }

    @Test
    void neither_side_shares_its_arrays_with_the_caller() {
        byte[] small = bytes("tiny");
        Envelope inline = claims.wrap(small);
        small[0] = 'X';
        assertArrayEquals(bytes("tiny"), claims.unwrap(inline));
        byte[] out = claims.unwrap(inline);
        out[0] = 'Y';
        assertArrayEquals(bytes("tiny"), claims.unwrap(inline));
    }

    @Test
    void a_missing_or_corrupted_blob_is_an_error_naming_the_claim() {
        Envelope envelope = claims.wrap(bytes("a large payload"));
        store.tamper(envelope.claim(), bytes("something else"));
        IllegalStateException corrupted = assertThrows(IllegalStateException.class, () -> claims.unwrap(envelope));
        assertTrue(corrupted.getMessage().contains(envelope.claim()), corrupted.getMessage());
        IllegalStateException missing = assertThrows(IllegalStateException.class,
                () -> claims.unwrap(new Envelope(null, "sha256:00")));
        assertTrue(missing.getMessage().contains("sha256:00"), missing.getMessage());
        assertThrows(IllegalArgumentException.class, () -> new ClaimCheck(store, -1));
    }
}
