package dojo;

import java.io.ByteArrayOutputStream;
import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;
import java.util.TreeMap;

/** Canonical Huffman coding for bytes. See README.md. */
public final class Huffman {
    private Huffman() {}

    public static Map<Integer, Integer> frequencies(byte[] data) {
        Map<Integer, Integer> counts = new TreeMap<>();
        for (byte b : data) {
            counts.merge(Byte.toUnsignedInt(b), 1, Integer::sum);
        }
        return counts;
    }

    public static double entropy(byte[] data) {
        double bits = 0;
        for (int count : frequencies(data).values()) {
            double p = (double) count / data.length;
            bits -= p * Math.log(p) / Math.log(2);
        }
        return bits;
    }

    public static Map<Integer, Integer> codeLengths(Map<Integer, Integer> frequencies) {
        if (frequencies.size() == 1) {
            return Map.of(frequencies.keySet().iterator().next(), 1);
        }
        PriorityQueue<Subtree> heap = new PriorityQueue<>(Comparator.comparingLong(Subtree::weight));
        frequencies.forEach((symbol, count) -> heap.add(new Subtree(count, List.of(symbol))));
        Map<Integer, Integer> lengths = new TreeMap<>();
        while (heap.size() > 1) {
            Subtree merged = heap.remove().with(heap.remove());
            merged.symbols().forEach(symbol -> lengths.merge(symbol, 1, Integer::sum));
            heap.add(merged);
        }
        return lengths;
    }

    public static Map<Integer, String> canonicalCodes(Map<Integer, Integer> lengths) {
        List<Integer> symbols = new ArrayList<>(lengths.keySet());
        symbols.sort(Comparator.<Integer>comparingInt(lengths::get).thenComparing(Comparator.naturalOrder()));
        Map<Integer, String> codes = new HashMap<>();
        int code = 0;
        int previous = 0;
        for (int symbol : symbols) {
            int length = lengths.get(symbol);
            code <<= length - previous;
            String digits = Integer.toBinaryString(code);
            codes.put(symbol, "0".repeat(length - digits.length()) + digits);
            code++;
            previous = length;
        }
        return codes;
    }

    public static byte[] encode(byte[] data) {
        if (data.length == 0) {
            return new byte[0];
        }
        Map<Integer, Integer> lengths = new TreeMap<>(codeLengths(frequencies(data)));
        Map<Integer, String> codes = canonicalCodes(lengths);
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        out.write(lengths.size() - 1);
        lengths.forEach((symbol, length) -> {
            out.write(symbol);
            out.write(length);
        });
        for (int shift = 24; shift >= 0; shift -= 8) {
            out.write(data.length >> shift);
        }
        int current = 0;
        int filled = 0;
        for (byte b : data) {
            for (char bit : codes.get(Byte.toUnsignedInt(b)).toCharArray()) {
                current = current << 1 | bit - '0';
                if (++filled == 8) {
                    out.write(current);
                    current = 0;
                    filled = 0;
                }
            }
        }
        if (filled > 0) {
            out.write(current << 8 - filled);
        }
        return out.toByteArray();
    }

    public static byte[] decode(byte[] blob) {
        if (blob.length == 0) {
            return new byte[0];
        }
        int count = Byte.toUnsignedInt(blob[0]) + 1;
        int header = 1 + 2 * count;
        if (blob.length < header + 4) {
            throw new IllegalArgumentException("truncated header");
        }
        Map<Integer, Integer> lengths = readTable(blob, count);
        int size = ByteBuffer.wrap(blob).getInt(header);
        // turn the table around: from the bits of a code to its symbol
        Map<String, Integer> symbols = new HashMap<>();
        canonicalCodes(lengths).forEach((symbol, code) -> symbols.put(code, symbol));
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        StringBuilder bits = new StringBuilder();
        for (int i = (header + 4) * 8; i < blob.length * 8; i++) {
            bits.append((blob[i / 8] >> 7 - i % 8 & 1) == 1 ? '1' : '0');
            Integer symbol = symbols.get(bits.toString());
            if (symbol != null) {
                out.write(symbol);
                bits.setLength(0);
                if (out.size() == size) {
                    return out.toByteArray();   // what is left is padding
                }
            }
        }
        throw new IllegalArgumentException("truncated data");
    }

    private static Map<Integer, Integer> readTable(byte[] blob, int count) {
        Map<Integer, Integer> lengths = new TreeMap<>();
        for (int i = 0; i < count; i++) {
            int length = Byte.toUnsignedInt(blob[2 + 2 * i]);
            if (length == 0 || lengths.put(Byte.toUnsignedInt(blob[1 + 2 * i]), length) != null) {
                throw new IllegalArgumentException("bad code table");
            }
        }
        return lengths;
    }

    private record Subtree(long weight, List<Integer> symbols) {
        Subtree with(Subtree other) {
            List<Integer> all = new ArrayList<>(symbols);
            all.addAll(other.symbols);
            return new Subtree(weight + other.weight, all);
        }
    }
}
