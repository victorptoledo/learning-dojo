package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.OptionalInt;
import org.junit.jupiter.api.Test;

class BitsTest {
    @Test
    void minus_five_in_eight_bits() {
        assertEquals("11111011", Bits.encodeTwos(-5, 8));
        assertEquals(-5, Bits.decodeTwos("1111_1011"));
    }

    @Test
    void pi_as_a_float() {
        Float32 pi = Bits.decodeF32(0x40490FDB);
        assertEquals(0, pi.sign());
        assertEquals(128, pi.biasedExponent());
        assertEquals(OptionalInt.of(1), pi.exponent());
        assertEquals(Float32.Kind.NORMAL, pi.kind());
        assertEquals(3.1415927, pi.value(), 1e-6);
    }

    @Test
    void the_euro_sign_takes_three_bytes() {
        assertArrayEquals(new byte[] {(byte) 0xE2, (byte) 0x82, (byte) 0xAC}, Bits.utf8Encode(0x20AC));
    }
}
