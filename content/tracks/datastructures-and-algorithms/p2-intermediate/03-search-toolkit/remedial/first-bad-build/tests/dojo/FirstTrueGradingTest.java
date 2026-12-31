package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Random;
import org.junit.jupiter.api.Test;

class FirstTrueGradingTest {
    @Test
    void every_border_of_small_ranges() {
        for (long low = -3; low <= 3; low++) {
            for (long high = low; high <= low + 9; high++) {
                for (long border = low; border <= high; border++) {
                    long from = border;
                    assertEquals(border, FirstTrue.firstTrue(low, high, n -> n >= from));
                }
            }
        }
    }

    @Test
    void few_tests_none_twice_and_never_outside() {
        for (long border : new long[] {0, 1, 500_000, 999_999, 1_000_000}) {
            List<Long> asked = new ArrayList<>();
            FirstTrue.firstTrue(0, 1_000_000, n -> {
                asked.add(n);
                return n >= border;
            });
            assertTrue(asked.size() <= 20, asked.size() + " tests for a million builds");
            assertEquals(asked.size(), new HashSet<>(asked).size(), "a build was tested twice");
            assertTrue(asked.stream().allMatch(n -> n >= 0 && n < 1_000_000), "a build that does not exist was tested");
        }
    }

    @Test
    void very_big_numbers() {
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> {
            long border = Long.MAX_VALUE - 5;
            assertEquals(border, FirstTrue.firstTrue(Long.MAX_VALUE - 1000, Long.MAX_VALUE, n -> n >= border));
        });
    }

    @Test
    void square_roots() {
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> {
            for (long n = 0; n < 2_000; n++) {
                assertEquals((long) Math.sqrt(n), FirstTrue.squareRoot(n), "the root of " + n);
            }
            assertEquals(3_037_000_499L, FirstTrue.squareRoot(Long.MAX_VALUE));
            assertEquals(2_999_999_999L, FirstTrue.squareRoot(9_000_000_000_000_000_000L - 1));
            assertEquals(3_000_000_000L, FirstTrue.squareRoot(9_000_000_000_000_000_000L));
        });
    }

    @Test
    void counting() {
        Random random = new Random(5);
        for (int i = 0; i < 300; i++) {
            int[] sorted = random.ints(random.nextInt(10), 0, 4).sorted().toArray();
            for (int value = -1; value <= 4; value++) {
                int wanted = value;
                assertEquals(Arrays.stream(sorted).filter(v -> v == wanted).count(), FirstTrue.count(sorted, value));
            }
        }
        assertEquals(1, FirstTrue.count(new int[] {1, Integer.MAX_VALUE}, Integer.MAX_VALUE));
    }

    @Test
    void counting_does_not_walk() {
        int[] same = new int[5_000_000];
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> {
            for (int i = 0; i < 100_000; i++) {
                assertEquals(same.length, FirstTrue.count(same, 0));
            }
        });
    }
}
