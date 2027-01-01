package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;
import java.util.Random;
import org.junit.jupiter.api.Test;

class HuffmanGradingTest {
    private static final byte[] SAMPLE = bytes("aaaabbc");
    private static final byte[] SAMPLE_BLOB = HexFormat.ofDelimiter(" ").parseHex("02 61 01 62 02 63 02 00 00 00 07 0a c0");

    private static byte[] bytes(String text) {
        return text.getBytes(StandardCharsets.ISO_8859_1);
    }

    private static byte[] allBytes() {
        byte[] all = new byte[256];
        for (int i = 0; i < 256; i++) all[i] = (byte) i;
        return all;
    }

    /** The weighted length of any Huffman code: the sum of every merge. */
    private static long optimalCost(Map<Integer, Integer> frequencies) {
        PriorityQueue<Long> heap = new PriorityQueue<>();
        frequencies.values().forEach(n -> heap.add((long) n));
        long cost = 0;
        while (heap.size() > 1) {
            long merged = heap.remove() + heap.remove();
            cost += merged;
            heap.add(merged);
        }
        return cost;
    }

    @Test
    void frequencies_and_entropy() {
        assertEquals(Map.of(97, 4, 98, 2, 99, 1), Huffman.frequencies(SAMPLE));
        assertEquals(Map.of(), Huffman.frequencies(new byte[0]));
        assertEquals(0, Huffman.entropy(new byte[0]));
        assertEquals(0, Huffman.entropy(bytes("aaaa")), 1e-12);
        assertEquals(8, Huffman.entropy(allBytes()), 1e-9);
        assertEquals(1, Huffman.entropy(bytes("aabb")), 1e-9);
        assertEquals(1.3787834934861753, Huffman.entropy(SAMPLE), 1e-9);
    }

    @Test
    void symbols_are_unsigned() {
        assertEquals(Map.of(255, 2, 128, 1), Huffman.frequencies(new byte[] {-1, -128, -1}));
    }

    @Test
    void code_lengths_are_optimal() {
        Random random = new Random(7);
        for (int round = 0; round < 30; round++) {
            Map<Integer, Integer> frequencies = new HashMap<>();
            int size = 2 + random.nextInt(39);
            while (frequencies.size() < size) frequencies.put(random.nextInt(256), 1 + random.nextInt(1000));
            Map<Integer, Integer> lengths = Huffman.codeLengths(frequencies);
            assertEquals(frequencies.keySet(), lengths.keySet());
            long cost = 0;
            double kraft = 0;
            for (int symbol : lengths.keySet()) {
                cost += (long) frequencies.get(symbol) * lengths.get(symbol);
                kraft += Math.pow(2, -lengths.get(symbol));
            }
            assertEquals(optimalCost(frequencies), cost);
            assertEquals(1, kraft, 1e-9);
        }
    }

    @Test
    void single_symbol_and_empty() {
        assertEquals(Map.of(65, 1), Huffman.codeLengths(Map.of(65, 10)));
        assertEquals(Map.of(), Huffman.codeLengths(Map.of()));
    }

    @Test
    void canonical_codes() {
        assertEquals(Map.of(97, "0", 98, "10", 99, "11"), Huffman.canonicalCodes(Map.of(97, 1, 98, 2, 99, 2)));
        assertEquals(
                Map.of(2, "00", 5, "01", 7, "10", 1, "110", 9, "111"),
                Huffman.canonicalCodes(Map.of(5, 2, 1, 3, 9, 3, 2, 2, 7, 2)));
    }

    @Test
    void no_code_is_the_start_of_another() {
        Map<Integer, Integer> frequencies = new HashMap<>();
        for (int s = 0; s < 30; s++) frequencies.put(s, s + 1);
        List<String> words = Huffman.canonicalCodes(Huffman.codeLengths(frequencies)).values().stream().sorted().toList();
        assertEquals(30, words.size());
        for (int i = 1; i < words.size(); i++) {
            assertFalse(words.get(i).startsWith(words.get(i - 1)), words.get(i - 1) + " starts " + words.get(i));
        }
    }

    @Test
    void encode_format() {
        assertArrayEquals(SAMPLE_BLOB, Huffman.encode(SAMPLE));
        assertArrayEquals(new byte[0], Huffman.encode(new byte[0]));
        assertArrayEquals(new byte[] {0, 122, 1, 0, 0, 0, 3, 0}, Huffman.encode(bytes("zzz")));
    }

    @Test
    void decode_inverts_encode() {
        assertArrayEquals(SAMPLE, Huffman.decode(SAMPLE_BLOB));
        assertArrayEquals(new byte[0], Huffman.decode(new byte[0]));
        Random random = new Random(42);
        byte[] alphabet = bytes("etaoin shrdlu\n\0\u00ff");
        for (int size : new int[] {1, 2, 10, 1000, 5000}) {
            byte[] data = new byte[size];
            for (int i = 0; i < size; i++) data[i] = alphabet[random.nextInt(alphabet.length)];
            assertArrayEquals(data, Huffman.decode(Huffman.encode(data)));
        }
        assertArrayEquals(allBytes(), Huffman.decode(Huffman.encode(allBytes())));
    }

    @Test
    void compression_tracks_entropy() {
        byte[] text = bytes("it was the best of times, it was the worst of times, ".repeat(40));
        byte[] blob = Huffman.encode(text);
        int header = 1 + 2 * Huffman.frequencies(text).size() + 4;
        long payloadBits = (blob.length - header) * 8L;
        double h = Huffman.entropy(text);
        assertTrue(h * text.length <= payloadBits, "no code can beat the entropy");
        assertTrue(payloadBits < (h + 1) * text.length + 8, "a Huffman code stays within one bit per symbol");
        assertTrue(blob.length < text.length * 0.6);
    }

    @Test
    void decode_rejects_damage() {
        for (byte[] blob : List.of(
                Arrays.copyOf(SAMPLE_BLOB, 5),
                Arrays.copyOf(SAMPLE_BLOB, SAMPLE_BLOB.length - 1),
                new byte[] {1, 97, 1, 97, 1, 0, 0, 0, 1, 0},
                new byte[] {1, 97, 1, 98, 0, 0, 0, 0, 1, 0})) {
            assertThrows(IllegalArgumentException.class, () -> Huffman.decode(blob), Arrays.toString(blob));
        }
    }
}
