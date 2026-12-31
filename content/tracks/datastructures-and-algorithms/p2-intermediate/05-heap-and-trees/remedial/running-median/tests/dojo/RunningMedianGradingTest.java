package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.Random;
import org.junit.jupiter.api.Test;

class RunningMedianGradingTest {
    @Test
    void the_same_as_sorting_every_time() {
        Random random = new Random(11);
        for (int round = 0; round < 150; round++) {
            var numbers = new RunningMedian();
            List<Integer> all = new ArrayList<>();
            for (int i = 1; i <= 25; i++) {
                int value = random.nextInt(-8, 9);
                numbers.add(value);
                all.add(value);
                List<Integer> sorted = all.stream().sorted().toList();
                double expected = (sorted.get((i - 1) / 2) + sorted.get(i / 2)) / 2.0;
                assertEquals(expected, numbers.median(), "the median of " + sorted);
                assertEquals(i, numbers.size());
            }
        }
    }

    @Test
    void no_numbers_no_median() {
        assertEquals(0, new RunningMedian().size());
        assertThrows(NoSuchElementException.class, () -> new RunningMedian().median());
    }

    @Test
    void very_big_and_very_small_numbers() {
        var big = new RunningMedian();
        big.add(Integer.MAX_VALUE);
        big.add(Integer.MAX_VALUE);
        assertEquals((double) Integer.MAX_VALUE, big.median());
        var small = new RunningMedian();
        small.add(Integer.MIN_VALUE);
        small.add(Integer.MIN_VALUE);
        assertEquals((double) Integer.MIN_VALUE, small.median());
        var both = new RunningMedian();
        both.add(Integer.MIN_VALUE);
        both.add(Integer.MAX_VALUE);
        assertEquals(-0.5, both.median());
    }

    @Test
    void a_million_numbers_with_a_median_after_each() {
        assertTimeoutPreemptively(Duration.ofSeconds(8), () -> {
            var numbers = new RunningMedian();
            for (int i = 0; i < 1_000_000; i++) {
                numbers.add(i);
                if (numbers.median() != i / 2.0) {
                    throw new AssertionError("wrong after " + i);
                }
            }
        });
    }
}
