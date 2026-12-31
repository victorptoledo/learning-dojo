package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.function.Predicate;
import org.junit.jupiter.api.Test;

class PropertyGradingTest {
    static void finds(List<Integer> expected, Predicate<List<Integer>> holds) {
        for (long seed = 0; seed < 5; seed++) {
            assertEquals(Optional.of(expected), Property.counterexample(holds, seed), "seed " + seed);
        }
    }

    @Test
    void a_true_rule_has_no_counterexample() {
        assertEquals(Optional.empty(), Property.counterexample(list -> {
            List<Integer> sorted = new ArrayList<>(list);
            Collections.sort(sorted);
            return sorted.size() == list.size();
        }, 3));
    }

    @Test
    void the_reason_is_all_that_is_left() {
        finds(List.of(0, 0, 0), list -> list.size() < 3);
        finds(List.of(-1, -1), list -> list.stream().filter(n -> n < 0).count() < 2);
        finds(List.of(-42), list -> list.stream().allMatch(n -> n > -42));
        finds(List.of(), list -> false);
    }

    @Test
    void a_maximum_that_begins_with_zero() {
        finds(List.of(-1), list -> {
            int max = 0;
            for (int n : list) {
                max = Math.max(max, n);
            }
            return list.isEmpty() || max == Collections.max(list);
        });
    }

    @Test
    void an_exception_is_a_failure() {
        finds(List.of(7), list -> list.stream().mapToInt(n -> 1 / (n - 7)).sum() < 1_000);
    }

    @Test
    void the_random_lists() {
        Set<Integer> sizes = new HashSet<>();
        Set<Integer> numbers = new HashSet<>();
        int[] runs = {0};
        Property.counterexample(list -> {
            runs[0]++;
            sizes.add(list.size());
            numbers.addAll(list);
            return true;
        }, 9);
        assertEquals(1_000, runs[0]);
        assertEquals(21, sizes.size());
        assertEquals(-100, Collections.min(numbers));
        assertEquals(100, Collections.max(numbers));
    }

    @Test
    void shrinking_step_by_step() {
        assertEquals(List.of(3, 9), Property.shrink(List.of(5, 80, 90, 2), list -> list.size() < 2 || list.get(0) < 3 || list.get(1) < 9));
        List<Integer> bad = List.of(50, 1, 60);
        List<Integer> small = Property.shrink(bad, list -> list.stream().mapToInt(n -> n).sum() <= 100);
        assertEquals(101, small.stream().mapToInt(n -> n).sum());
        assertEquals(List.of(50, 1, 60), bad);
    }

    @Test
    void a_predicate_that_changes_its_list() {
        assertEquals(Optional.of(List.of(0, 0)), Property.counterexample(list -> {
            boolean fine = list.size() < 2;
            list.clear();
            return fine;
        }, 4));
        assertTrue(Property.counterexample(list -> list.add(1), 4).isEmpty());
    }
}
