package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.lang.management.ManagementFactory;
import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class TidyHeapGradingTest {
    private static long allocatedBytes() {
        var bean = (com.sun.management.ThreadMXBean) ManagementFactory.getThreadMXBean();
        return bean.getCurrentThreadAllocatedBytes();
    }

    /** Fills the pile with large values and returns weak references to them. */
    private static List<WeakReference<byte[]>> fill(Pile<byte[]> pile, int count) {
        List<WeakReference<byte[]>> references = new ArrayList<>();
        for (int i = 0; i < count; i++) {
            byte[] value = new byte[10_000];
            references.add(new WeakReference<>(value));
            pile.push(value);
        }
        return references;
    }

    private static long alive(List<WeakReference<byte[]>> references) throws InterruptedException {
        long alive = references.size();
        for (int attempt = 0; attempt < 20 && alive > 0; attempt++) {
            System.gc();
            Thread.sleep(20);
            alive = references.stream().filter(reference -> reference.get() != null).count();
        }
        return alive;
    }

    @Test
    void adds_up_valid_lines() {
        assertEquals(0, ScoreLine.sum("0"));
        assertEquals(7, ScoreLine.sum("007"));
        assertEquals(6, ScoreLine.sum("1,2,3"));
        assertEquals(Long.MAX_VALUE, ScoreLine.sum("" + Long.MAX_VALUE));
        assertEquals(Long.MAX_VALUE, ScoreLine.sum((Long.MAX_VALUE - 1) + ",1"));
    }

    @Test
    void refuses_other_lines() {
        for (String line : List.of("", ",", "1,", ",1", "1,,2", "1, 2", "-1", "+1", "1.5", "a", "1;2", "\u0661")) {
            assertEquals(-1, ScoreLine.sum(line), "line: '" + line + "'");
        }
    }

    @Test
    void refuses_a_sum_that_does_not_fit() {
        for (String line : List.of("9223372036854775808", "99999999999999999999,1", Long.MAX_VALUE + ",1",
                "1," + Long.MAX_VALUE + ",0")) {
            assertEquals(-1, ScoreLine.sum(line), "line: " + line);
        }
    }

    @Test
    void allocates_nothing() {
        String[] lines = {"12,7,30", "1,,2", "5", "99999999999999999999", "100,200,300,400", "x"};
        long check = 0;
        for (int i = 0; i < 50_000; i++) {
            check += ScoreLine.sum(lines[i % lines.length]);
        }
        int calls = 200_000;
        long before = allocatedBytes();
        for (int i = 0; i < calls; i++) {
            check += ScoreLine.sum(lines[i % lines.length]);
        }
        long perCall = (allocatedBytes() - before) / calls;
        assertTrue(check > 0);
        assertTrue(perCall < 8, "each call allocates " + perCall + " bytes, and the budget is 0");
    }

    @Test
    void a_pile_is_last_in_first_out() {
        var pile = new Pile<Integer>();
        for (int i = 0; i < 100; i++) {
            pile.push(i);
        }
        assertEquals(100, pile.size());
        for (int i = 99; i >= 0; i--) {
            assertEquals(i, pile.pop());
        }
        assertNull(pile.pop());
        assertEquals(0, pile.size());
        pile.push(5);
        assertEquals(5, pile.pop());
    }

    @Test
    void a_popped_value_can_be_collected() throws InterruptedException {
        var pile = new Pile<byte[]>();
        var references = fill(pile, 50);
        for (int i = 0; i < 40; i++) {
            pile.pop();
        }
        assertEquals(0, alive(references.subList(10, 50)), "values that the pile still points to after pop()");
        assertEquals(10, pile.size());
        assertTrue(references.subList(0, 10).stream().allMatch(r -> r.get() != null), "these are still in the pile");
    }

    @Test
    void a_cleared_pile_keeps_nothing() throws InterruptedException {
        var pile = new Pile<byte[]>();
        var references = fill(pile, 50);
        pile.clear();
        assertEquals(0, alive(references), "values that the pile still points to after clear()");
        assertEquals(0, pile.size());
        assertNull(pile.pop());
    }
}
