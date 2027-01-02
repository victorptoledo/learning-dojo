package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.Float32.Kind;
import java.nio.charset.StandardCharsets;
import java.util.HexFormat;
import java.util.List;
import java.util.OptionalInt;
import java.util.Random;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

class BitsGradingTest {
    private static byte[] hex(String bytes) {
        return HexFormat.ofDelimiter(" ").parseHex(bytes);
    }

    private static byte[] utf8(String text) {
        return text.getBytes(StandardCharsets.UTF_8);
    }

    @ParameterizedTest
    @CsvSource({
        "5, 8, 00000101", "-1, 8, 11111111", "-128, 8, 10000000", "127, 8, 01111111",
        "0, 1, 0", "-1, 1, 1", "-2, 16, 1111111111111110",
    })
    void encode_twos_examples(long value, int width, String bits) {
        assertEquals(bits, Bits.encodeTwos(value, width));
    }

    @ParameterizedTest
    @CsvSource({"128, 8", "-129, 8", "1, 1", "2147483648, 32", "0, 0", "0, 65", "0, -1"})
    void encode_twos_rejects_what_does_not_fit(long value, int width) {
        assertThrows(IllegalArgumentException.class, () -> Bits.encodeTwos(value, width));
    }

    @ParameterizedTest
    @CsvSource({
        "0, 0", "1, -1", "01111111, 127", "10000000, -128",
        "1000_0000_0000_0000_0000_0000_0000_0000, -2147483648",
    })
    void decode_twos_examples(String bits, long value) {
        assertEquals(value, Bits.decodeTwos(bits));
    }

    @ParameterizedTest
    @ValueSource(strings = {"", "_", "102", "0b101", " 1", "00000000000000000000000000000000000000000000000000000000000000001"})
    void decode_twos_rejects_garbage(String bits) {
        assertThrows(IllegalArgumentException.class, () -> Bits.decodeTwos(bits));
    }

    @Test
    void twos_round_trip_for_random_values() {
        Random random = new Random(7);
        for (int round = 0; round < 500; round++) {
            int width = 2 + random.nextInt(63);
            long value = random.nextLong() >> 64 - width;
            String bits = Bits.encodeTwos(value, width);
            assertEquals(width, bits.length());
            assertEquals(value, Bits.decodeTwos(bits));
            assertEquals(value & -1L >>> 64 - width, Long.parseUnsignedLong(bits, 2));
        }
    }

    @Test
    void the_whole_long_fits_in_64_bits() {
        assertEquals("1" + "0".repeat(63), Bits.encodeTwos(Long.MIN_VALUE, 64));
        assertEquals(Long.MAX_VALUE, Bits.decodeTwos("0" + "1".repeat(63)));
        assertEquals(Long.MIN_VALUE, Bits.wrap(Long.MIN_VALUE, 64));
    }

    @ParameterizedTest
    @CsvSource({
        "2147483648, 32, -2147483648", "255, 8, -1", "256, 8, 0", "3000000000, 32, -1294967296",
        "-129, 8, 127", "42, 32, 42", "1, 1, -1",
    })
    void wrap_matches_fixed_width_overflow(long value, int width, long wrapped) {
        assertEquals(wrapped, Bits.wrap(value, width));
    }

    @Test
    void decode_f32_normal_numbers() {
        assertEquals(new Float32(0, 127, 0, Kind.NORMAL, OptionalInt.of(0), 1.0), Bits.decodeF32(0x3F800000));
        Float32 tenth = Bits.decodeF32(0x3DCCCCCD);
        assertEquals(OptionalInt.of(-4), tenth.exponent());
        assertEquals(0x4CCCCD, tenth.fraction());
        assertEquals((double) 0.1f, tenth.value());
        Float32 minus = Bits.decodeF32(0xC0490FDB);
        assertEquals(1, minus.sign());
        assertEquals((double) Float.intBitsToFloat(0xC0490FDB), minus.value());
    }

    @Test
    void decode_f32_zero_and_negative_zero() {
        assertEquals(new Float32(0, 0, 0, Kind.ZERO, OptionalInt.empty(), 0.0), Bits.decodeF32(0));
        assertEquals(new Float32(1, 0, 0, Kind.ZERO, OptionalInt.empty(), -0.0), Bits.decodeF32(0x80000000));
    }

    @Test
    void decode_f32_subnormals() {
        assertEquals(new Float32(0, 0, 1, Kind.SUBNORMAL, OptionalInt.of(-126), Math.pow(2, -149)), Bits.decodeF32(1));
        Float32 largest = Bits.decodeF32(0x007FFFFF);
        assertEquals(Kind.SUBNORMAL, largest.kind());
        assertEquals((double) Float.intBitsToFloat(0x007FFFFF), largest.value());
        Float32 smallestNormal = Bits.decodeF32(0x00800000);
        assertEquals(Kind.NORMAL, smallestNormal.kind());
        assertEquals((double) Float.MIN_NORMAL, smallestNormal.value());
    }

    @Test
    void decode_f32_infinities_and_nan() {
        assertEquals(new Float32(0, 255, 0, Kind.INFINITY, OptionalInt.empty(), Double.POSITIVE_INFINITY), Bits.decodeF32(0x7F800000));
        assertEquals(Double.NEGATIVE_INFINITY, Bits.decodeF32(0xFF800000).value());
        for (int word : new int[] {0x7FC00000, 0x7F800001, 0xFFFFFFFF}) {
            Float32 nan = Bits.decodeF32(word);
            assertEquals(Kind.NAN, nan.kind());
            assertEquals(OptionalInt.empty(), nan.exponent());
            assertTrue(Double.isNaN(nan.value()));
        }
    }

    @Test
    void decode_f32_matches_the_hardware_for_random_words() {
        Random random = new Random(32);
        for (int round = 0; round < 3000; round++) {
            int word = random.nextInt();
            Float32 decoded = Bits.decodeF32(word);
            assertEquals(word, decoded.sign() << 31 | decoded.biasedExponent() << 23 | decoded.fraction());
            assertEquals((double) Float.intBitsToFloat(word), decoded.value());
        }
    }

    @ParameterizedTest
    @CsvSource({
        "0x41, 41", "0, 00", "0xE9, c3 a9", "0x7FF, df bf", "0x800, e0 a0 80", "0xFFFF, ef bf bf",
        "0x1F600, f0 9f 98 80", "0x10FFFF, f4 8f bf bf",
    })
    void utf8_encode_each_length(int codePoint, String bytes) {
        assertArrayEquals(hex(bytes), Bits.utf8Encode(codePoint));
    }

    @ParameterizedTest
    @ValueSource(ints = {-1, 0x110000, 0xD800, 0xDFFF})
    void utf8_encode_rejects_what_is_not_a_scalar_value(int codePoint) {
        assertThrows(IllegalArgumentException.class, () -> Bits.utf8Encode(codePoint));
    }

    @Test
    void utf8_round_trip_matches_the_library() {
        Random random = new Random(8);
        int[] limits = {0x80, 0x800, 0xD800, 0x110000};
        for (int round = 0; round < 2000; round++) {
            int codePoint = random.nextInt(limits[round % 4]);
            if (codePoint >= 0xD800 && codePoint <= 0xDFFF) continue;
            byte[] expected = utf8(Character.toString(codePoint));
            assertArrayEquals(expected, Bits.utf8Encode(codePoint));
            assertEquals(List.of(codePoint), Bits.utf8Decode(expected));
        }
    }

    @Test
    void utf8_decode_a_mixed_string() {
        String text = "José paid 5 € 😀";
        assertEquals(text.codePoints().boxed().toList(), Bits.utf8Decode(utf8(text)));
        assertEquals(List.of(), Bits.utf8Decode(new byte[0]));
    }

    @ParameterizedTest(name = "{2}")
    @CsvSource({
        "80, 0, continuation byte without a lead", "c3, 0, truncated", "e2 82, 0, truncated after two bytes",
        "c3 41, 1, bad continuation", "e2 82 41, 2, bad second continuation", "c0 80, 0, overlong NUL",
        "e0 80 af, 0, overlong slash", "f0 80 80 80, 0, overlong in four bytes", "ed a0 80, 0, a surrogate",
        "f4 90 80 80, 0, above U+10FFFF", "ff, 0, never valid",
    })
    void utf8_decode_reports_the_offset_of_malformed_input(String bytes, int offset, String problem) {
        byte[] data = hex("6f 6b " + bytes);
        var error = assertThrows(MalformedUtf8Exception.class, () -> Bits.utf8Decode(data), problem);
        assertEquals(2 + offset, error.offset(), problem);
    }

    @Test
    void structure_no_shortcuts_in_the_solution() {
        for (String name : GradingSupport.allClasses()) {
            String code = GradingSupport.code(name);
            for (String shortcut : List.of(
                    "\\bFloat\\.", "\\bByteBuffer\\b", "\\bgetBytes\\b", "\\bnew String\\b", "\\bStandardCharsets\\b",
                    "\\bCharset\\b", "\\bto(Binary|Hex|Octal)String\\b", "\\bparse(Unsigned)?(Int|Long)\\b",
                    "\\bCharacter\\.to(String|Chars)\\b", "\\bcodePoints\\b")) {
                assertEquals(0, GradingSupport.count(code, shortcut),
                        "do the bit work yourself: " + name + " uses " + shortcut.replace("\\b", ""));
            }
        }
    }
}
