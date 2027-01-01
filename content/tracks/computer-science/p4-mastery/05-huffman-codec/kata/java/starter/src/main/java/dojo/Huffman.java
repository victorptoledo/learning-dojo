package dojo;

import java.util.HashMap;
import java.util.Map;

/** Canonical Huffman coding for bytes. See README.md. */
public final class Huffman {
    private Huffman() {}

    public static Map<Integer, Integer> frequencies(byte[] data) {
        return Map.of();
    }

    public static double entropy(byte[] data) {
        return 8;
    }

    public static Map<Integer, Integer> codeLengths(Map<Integer, Integer> frequencies) {
        Map<Integer, Integer> lengths = new HashMap<>();
        frequencies.keySet().forEach(symbol -> lengths.put(symbol, 8));
        return lengths;
    }

    public static Map<Integer, String> canonicalCodes(Map<Integer, Integer> lengths) {
        Map<Integer, String> codes = new HashMap<>();
        lengths.keySet().forEach(symbol -> codes.put(symbol, Integer.toBinaryString(symbol | 256).substring(1)));
        return codes;
    }

    public static byte[] encode(byte[] data) {
        return data.clone();
    }

    public static byte[] decode(byte[] blob) {
        return blob.clone();
    }
}
