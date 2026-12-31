package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import org.junit.jupiter.api.Test;

class MergePatchGradingTest {
    /** A map that keeps its order and can have null. */
    static Map<String, Object> o(Object... members) {
        Map<String, Object> map = new LinkedHashMap<>();
        for (int i = 0; i < members.length; i += 2) {
            map.put((String) members[i], members[i + 1]);
        }
        return map;
    }

    @Test
    void the_examples_of_the_standard() {
        assertEquals(o("a", "c"), MergePatch.apply(o("a", "b"), o("a", "c")));
        assertEquals(o("a", "b", "b", "c"), MergePatch.apply(o("a", "b"), o("b", "c")));
        assertEquals(o("b", "c"), MergePatch.apply(o("a", "b", "b", "c"), o("a", null)));
        assertEquals(o("a", "c"), MergePatch.apply(o("a", List.of("b")), o("a", "c")));
        assertEquals(o("a", o("b", "d")), MergePatch.apply(o("a", o("b", "c")), o("a", o("b", "d", "c", null))));
        assertEquals(List.of("c"), MergePatch.apply(o("a", "b"), List.of("c")));
        assertNull(MergePatch.apply(o("a", "foo"), null));
        assertEquals(o("a", "b"), MergePatch.apply(List.of(1, 2), o("a", "b", "c", null)));
        assertEquals(o("a", o("bb", o())), MergePatch.apply(o(), o("a", o("bb", o("ccc", null)))));
    }

    @Test
    void nothing_is_changed_in_place() {
        var inner = o("x", 1);
        var target = o("b", inner, "a", 2);
        var patch = o("b", o("y", 3), "c", 4);
        assertEquals("{b={x=1, y=3}, a=2, c=4}", MergePatch.apply(target, patch).toString());
        assertEquals("{b={x=1}, a=2}", target.toString());
        assertEquals("{b={y=3}, c=4}", patch.toString());
    }

    @Test
    void the_smallest_difference() {
        assertEquals(o(), MergePatch.diff(o("a", 1), o("a", 1)));
        assertEquals(o("a", 2, "c", null), MergePatch.diff(o("a", 1, "b", 1, "c", 1), o("a", 2, "b", 1)));
        assertEquals(o("p", o("city", "Porto")), MergePatch.diff(o("p", o("name", "Ada", "city", "Lisbon")), o("p", o("name", "Ada", "city", "Porto"))));
        assertEquals(o("l", List.of(1, 2)), MergePatch.diff(o("l", List.of(1)), o("l", List.of(1, 2))));
        assertEquals("text", MergePatch.diff(o("a", 1), "text"));
        assertEquals(o("a", o("b", 1)), MergePatch.diff(o("a", 5), o("a", o("b", 1))));
    }

    @Test
    void what_a_patch_cannot_say() {
        assertTrue(MergePatch.canDiff(o("a", 1, "b", o("c", "x"))));
        assertFalse(MergePatch.canDiff(o("a", null)));
        assertFalse(MergePatch.canDiff(o("a", o("b", null))));
        assertTrue(MergePatch.canDiff(o("a", Arrays.asList(null, o("b", null)))));
        assertTrue(MergePatch.canDiff(null));
    }

    static Object random(Random random, int depth) {
        return switch (random.nextInt(depth == 0 ? 3 : 6)) {
            case 0 -> random.nextInt(3);
            case 1 -> "t" + random.nextInt(3);
            case 2 -> List.of(random.nextInt(2));
            default -> {
                Map<String, Object> map = o();
                for (int i = random.nextInt(4); i > 0; i--) {
                    map.put("k" + random.nextInt(4), random(random, depth - 1));
                }
                yield map;
            }
        };
    }

    @Test
    void there_and_never_twice() {
        Random random = new Random(3);
        for (int i = 0; i < 5_000; i++) {
            Object from = random(random, 3);
            Object to = random(random, 3);
            Object patch = MergePatch.diff(from, to);
            Object once = MergePatch.apply(from, patch);
            assertEquals(to, once, from + " with " + patch);
            assertEquals(once, MergePatch.apply(once, patch), "twice is not the same as once: " + patch);
        }
    }
}
