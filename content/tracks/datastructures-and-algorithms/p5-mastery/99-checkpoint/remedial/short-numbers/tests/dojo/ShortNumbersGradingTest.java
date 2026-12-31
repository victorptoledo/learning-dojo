package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.Arrays;
import java.util.Random;
import java.util.stream.LongStream;
import org.junit.jupiter.api.Test;

class ShortNumbersGradingTest {
    static int length(long number) {
        return assertTimeoutPreemptively(Duration.ofSeconds(2), () -> ShortNumbers.encode(new long[] {number}).length);
    }

    @Test
    void as_few_bytes_as_possible() {
        assertEquals(1, length(0));
        assertEquals(1, length(127));
        assertEquals(2, length(128));
        assertEquals(2, length(16_383));
        assertEquals(3, length(16_384));
        assertEquals(5, length(0xFFFFFFFFL));
        assertEquals(9, length(Long.MAX_VALUE));
        assertEquals(10, length(-1));
        assertEquals(10, length(Long.MIN_VALUE));
    }

    @Test
    void every_number_comes_back() {
        Random random = new Random(51);
        long[] numbers = LongStream.range(0, 20_000).map(i -> random.nextLong() >>> random.nextInt(64)).toArray();
        numbers[0] = Long.MIN_VALUE;
        numbers[1] = -1;
        numbers[2] = Long.MAX_VALUE;
        byte[] bytes = assertTimeoutPreemptively(Duration.ofSeconds(5), () -> ShortNumbers.encode(numbers));
        assertArrayEquals(numbers, ShortNumbers.decode(bytes));
        assertArrayEquals(new long[0], ShortNumbers.decode(ShortNumbers.encode(new long[0])));
    }

    @Test
    void broken_bytes_are_refused() {
        assertArrayEquals(new long[] {128}, ShortNumbers.decode(new byte[] {(byte) 0x80, 1}));
        assertThrows(IllegalArgumentException.class, () -> ShortNumbers.decode(new byte[] {(byte) 0x80}));
        assertThrows(IllegalArgumentException.class, () -> ShortNumbers.decode(new byte[] {5, (byte) 0xAC}));
        byte[] tooLong = new byte[11];
        Arrays.fill(tooLong, 0, 10, (byte) 0x80);
        assertThrows(IllegalArgumentException.class, () -> ShortNumbers.decode(tooLong));
    }

    @Test
    void sorted_numbers_store_only_the_steps() {
        assertArrayEquals(ShortNumbers.encode(new long[] {1000, 3, 7}), ShortNumbers.encodeSorted(new long[] {1000, 1003, 1010}));
        long[] pages = LongStream.range(0, 10_000).map(i -> 9_000_000_000L + i * 100).toArray();
        long[] before = pages.clone();
        byte[] bytes = ShortNumbers.encodeSorted(pages);
        assertEquals(5 + 9_999, bytes.length);
        assertArrayEquals(before, pages, "the array was changed");
        assertArrayEquals(pages, ShortNumbers.decodeSorted(bytes));
    }

    @Test
    void sorted_numbers_can_start_below_zero() {
        long[] numbers = {Long.MIN_VALUE, -5, -5, 0, Long.MAX_VALUE};
        assertArrayEquals(numbers, ShortNumbers.decodeSorted(ShortNumbers.encodeSorted(numbers)));
        assertArrayEquals(new long[0], ShortNumbers.decodeSorted(ShortNumbers.encodeSorted(new long[0])));
    }
}
