package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;

import java.nio.charset.StandardCharsets;
import java.util.Map;
import org.junit.jupiter.api.Test;

class HuffmanTest {
    @Test
    void frequencies_counts_bytes() {
        assertEquals(Map.of(97, 2, 98, 1, 99, 1), Huffman.frequencies(bytes("abca")));
    }

    @Test
    void canonical_codes_for_three_symbols() {
        assertEquals(Map.of(97, "0", 98, "10", 99, "11"), Huffman.canonicalCodes(Map.of(97, 1, 98, 2, 99, 2)));
    }

    @Test
    void round_trip() {
        byte[] data = bytes("hello, huffman");
        assertArrayEquals(data, Huffman.decode(Huffman.encode(data)));
    }

    private static byte[] bytes(String text) {
        return text.getBytes(StandardCharsets.ISO_8859_1);
    }
}
