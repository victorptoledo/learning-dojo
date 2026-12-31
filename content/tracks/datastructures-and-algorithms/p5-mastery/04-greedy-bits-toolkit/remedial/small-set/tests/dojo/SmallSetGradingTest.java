package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;

class SmallSetGradingTest {
    static TreeSet<Integer> random(Random random) {
        TreeSet<Integer> numbers = new TreeSet<>();
        random.ints(random.nextInt(12), 0, 64).forEach(numbers::add);
        return numbers;
    }

    static SmallSet of(Iterable<Integer> numbers) {
        SmallSet set = new SmallSet(0);
        for (int number : numbers) {
            set = set.with(number);
        }
        return set;
    }

    @Test
    void the_same_as_a_tree_set() {
        Random random = new Random(41);
        for (int round = 0; round < 300; round++) {
            TreeSet<Integer> a = random(random);
            TreeSet<Integer> b = random(random);
            SmallSet x = of(a);
            SmallSet y = of(b);
            assertEquals(new ArrayList<>(a), x.toList());
            assertEquals(a.size(), x.size());
            for (int i = 0; i < 64; i++) {
                assertEquals(a.contains(i), x.contains(i));
                TreeSet<Integer> less = new TreeSet<>(a);
                less.remove(i);
                assertEquals(new ArrayList<>(less), x.without(i).toList());
            }
            TreeSet<Integer> all = new TreeSet<>(a);
            all.addAll(b);
            assertEquals(new ArrayList<>(all), x.union(y).toList());
            TreeSet<Integer> both = new TreeSet<>(a);
            both.retainAll(b);
            assertEquals(new ArrayList<>(both), x.intersection(y).toList());
            TreeSet<Integer> rest = new TreeSet<>(a);
            rest.removeAll(b);
            assertEquals(new ArrayList<>(rest), x.minus(y).toList());
            assertEquals(b.containsAll(a), x.isSubsetOf(y));
            assertTrue(x.intersection(y).isSubsetOf(x) && x.isSubsetOf(x) && x.isSubsetOf(x.union(y)));
        }
    }

    @Test
    void the_highest_bits() {
        SmallSet set = new SmallSet(0).with(63).with(32).with(0);
        assertEquals(List.of(0, 32, 63), set.toList());
        assertFalse(set.contains(31));
        assertEquals(List.of(0, 32), set.without(63).toList());
        assertEquals(64, new SmallSet(-1).size());
        assertEquals(64, new SmallSet(-1).toList().size());
    }

    @Test
    void numbers_that_do_not_fit() {
        for (int wrong : new int[] {-1, 64, 65}) {
            assertThrows(IllegalArgumentException.class, () -> new SmallSet(1).with(wrong));
            assertThrows(IllegalArgumentException.class, () -> new SmallSet(1).without(wrong));
            assertThrows(IllegalArgumentException.class, () -> new SmallSet(1).contains(wrong));
        }
    }

    @Test
    void all_subsets_from_the_biggest_to_the_empty_one() {
        assertEquals(List.of(0b1010L, 0b1000L, 0b0010L, 0L), new SmallSet(0b1010).subsets().stream().map(SmallSet::bits).toList());
        assertEquals(List.of(new SmallSet(0)), new SmallSet(0).subsets());
    }

    @Test
    void subsets_of_far_apart_numbers_are_quick() {
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> {
            SmallSet set = of(List.of(0, 7, 14, 21, 28, 35, 42, 49, 56, 60));
            assertEquals(1024, set.subsets().size());
            assertTrue(set.subsets().stream().allMatch(sub -> sub.isSubsetOf(set)));
        });
    }
}
