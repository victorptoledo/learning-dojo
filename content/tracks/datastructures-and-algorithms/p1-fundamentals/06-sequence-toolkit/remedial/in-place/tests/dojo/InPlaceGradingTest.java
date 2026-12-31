package dojo;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.Arrays;
import java.util.Random;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class InPlaceGradingTest {
    final Random random = new Random(7);

    int[] sorted(int size, int range) {
        return random.ints(size, -range, range + 1).sorted().toArray();
    }

    void checkUnique(int[] values) {
        int[] expected = Arrays.stream(values).distinct().toArray();
        int count = InPlace.unique(values);
        assertEquals(expected.length, count);
        assertArrayEquals(expected, Arrays.copyOf(values, count));
    }

    @Test
    void unique_values() {
        checkUnique(new int[] {});
        checkUnique(new int[] {4});
        checkUnique(new int[] {0, 0, 0});
        checkUnique(new int[] {Integer.MIN_VALUE, Integer.MIN_VALUE, 1});
        for (int i = 0; i < 300; i++) {
            checkUnique(sorted(random.nextInt(12), 4));
        }
    }

    @Test
    void zeros_last() {
        for (int i = 0; i < 300; i++) {
            int[] values = random.ints(random.nextInt(10), -2, 3).toArray();
            int[] rest = Arrays.stream(values).filter(v -> v != 0).toArray();
            InPlace.zerosLast(values);
            assertArrayEquals(Arrays.copyOf(rest, values.length), values);
        }
    }

    void checkMerge(int[] first, int[] second) {
        int[] a = Arrays.copyOf(first, first.length + second.length);
        Arrays.fill(a, first.length, a.length, 99);
        int[] expected = IntStream.concat(Arrays.stream(first), Arrays.stream(second)).sorted().toArray();
        InPlace.mergeInto(a, first.length, second);
        assertArrayEquals(expected, a);
    }

    @Test
    void merging() {
        checkMerge(new int[] {}, new int[] {});
        checkMerge(new int[] {}, new int[] {1, 2});
        checkMerge(new int[] {1, 2}, new int[] {});
        checkMerge(new int[] {5, 6}, new int[] {1, 2});
        for (int i = 0; i < 300; i++) {
            checkMerge(sorted(random.nextInt(8), 5), sorted(random.nextInt(8), 5));
        }
    }

    @Test
    void one_walk_is_enough_for_a_million_values() {
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> {
            checkUnique(sorted(1_000_000, 400_000));
            int[] zeros = new int[1_000_000];
            zeros[999_999] = 1;
            InPlace.zerosLast(zeros);
            assertEquals(1, zeros[0]);
            checkMerge(sorted(500_000, 1_000_000), sorted(500_000, 1_000_000));
        });
    }
}
