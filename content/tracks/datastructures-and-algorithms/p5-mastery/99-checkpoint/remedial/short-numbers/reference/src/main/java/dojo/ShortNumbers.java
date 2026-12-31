package dojo;

import java.io.ByteArrayOutputStream;
import java.util.stream.LongStream;

/** Numbers with as few bytes as they need. */
public class ShortNumbers {
    public static byte[] encode(long[] numbers) {
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        for (long number : numbers) {
            long left = number;
            while ((left & ~0x7FL) != 0) {
                out.write((int) (left & 0x7F | 0x80));
                left >>>= 7;
            }
            out.write((int) left);
        }
        return out.toByteArray();
    }

    public static long[] decode(byte[] bytes) {
        LongStream.Builder numbers = LongStream.builder();
        long number = 0;
        int shift = 0;
        for (byte b : bytes) {
            if (shift > 63) {
                throw new IllegalArgumentException("a number with more than 10 bytes");
            }
            number |= (long) (b & 0x7F) << shift;
            shift += 7;
            if (b >= 0) {
                numbers.add(number);
                number = 0;
                shift = 0;
            }
        }
        if (shift != 0) {
            throw new IllegalArgumentException("the last number is not complete");
        }
        return numbers.build().toArray();
    }

    /** The first number and then the differences. */
    public static byte[] encodeSorted(long[] sorted) {
        long[] steps = sorted.clone();
        for (int i = steps.length - 1; i > 0; i--) {
            steps[i] -= steps[i - 1];
        }
        return encode(steps);
    }

    public static long[] decodeSorted(byte[] bytes) {
        long[] numbers = decode(bytes);
        for (int i = 1; i < numbers.length; i++) {
            numbers[i] += numbers[i - 1];
        }
        return numbers;
    }
}
