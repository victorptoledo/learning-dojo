package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class VisibleTest {
    @Test
    void parses_a_simple_header() {
        String sig = "ab".repeat(32);
        assertEquals(new SignatureHeader(1700000000L, List.of(sig)), SignatureHeader.parse("t=1700000000,v1=" + sig));
    }

    @Test
    void hashes_the_empty_string() {
        assertEquals("e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", Digests.sha256Hex(""));
    }
}
