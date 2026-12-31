package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;

import org.junit.jupiter.api.Test;

class ShortNumbersTest {
    @Test
    void three_hundred_needs_two_bytes() {
        assertArrayEquals(new byte[] {5, (byte) 0b10101100, 0b10}, ShortNumbers.encode(new long[] {5, 300}));
        assertArrayEquals(new long[] {5, 300}, ShortNumbers.decode(new byte[] {5, (byte) 0b10101100, 0b10}));
    }
}
