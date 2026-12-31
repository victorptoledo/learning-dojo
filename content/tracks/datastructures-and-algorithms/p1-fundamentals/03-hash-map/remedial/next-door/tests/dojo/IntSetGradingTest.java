package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.HashSet;
import java.util.Random;
import java.util.Set;
import org.junit.jupiter.api.Test;

class IntSetGradingTest {
    @Test
    void the_same_answers_as_a_hash_set() {
        Random random = new Random(1);
        for (int round = 0; round < 200; round++) {
            var set = new IntSet();
            Set<Integer> expected = new HashSet<>();
            for (int i = 0; i < 60; i++) {
                int value = random.nextInt(-40, 40);
                assertEquals(expected.contains(value), set.contains(value));
                assertEquals(expected.add(value), set.add(value));
                assertEquals(expected.size(), set.size());
            }
            for (int value = -45; value < 45; value++) {
                assertEquals(expected.contains(value), set.contains(value));
            }
        }
    }

    @Test
    void the_table_grows_when_more_than_half_is_used() {
        var set = new IntSet();
        int[] expected = {8, 8, 8, 8, 16, 16, 16, 16, 32};
        for (int i = 0; i < expected.length; i++) {
            set.add(i);
            set.add(i);
            assertEquals(expected[i], set.places(), "places after " + (i + 1) + " values");
        }
    }

    @Test
    void the_walk_goes_on_from_the_last_place_to_the_first() {
        // Four values whose home is the last of the 8 places.
        var set = new IntSet();
        int found = 0;
        int[] values = new int[5];
        for (int value = 1; found < 5; value++) {
            if ((value * 0x9E3779B9) >>> 29 == 7) {
                values[found++] = value;
            }
        }
        for (int i = 0; i < 4; i++) {
            assertTrue(set.add(values[i]));
        }
        for (int i = 0; i < 4; i++) {
            assertTrue(set.contains(values[i]));
        }
        assertFalse(set.contains(values[4]));
    }

    @Test
    void a_million_values() {
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> {
            var set = new IntSet();
            for (int i = 0; i < 1_000_000; i++) {
                set.add(i * 1024);
            }
            assertEquals(1_000_000, set.size());
            assertEquals(1 << 21, set.places());
            for (int i = 0; i < 1_000_000; i++) {
                if (!set.contains(i * 1024) || set.contains(i * 1024 + 1)) {
                    throw new AssertionError("wrong answer for " + i);
                }
            }
        });
    }
}
