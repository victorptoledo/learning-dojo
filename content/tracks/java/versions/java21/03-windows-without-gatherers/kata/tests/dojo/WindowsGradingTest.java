package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class WindowsGradingTest {
    private static final List<Integer> FIVE = List.of(1, 2, 3, 4, 5);

    @Test
    void fixed_windows_split_the_list_in_order() {
        assertEquals(List.of(List.of(1, 2), List.of(3, 4), List.of(5)), Windows.fixed(FIVE, 2));
        assertEquals(List.of(List.of(1, 2, 3, 4, 5)), Windows.fixed(FIVE, 5));
        assertEquals(List.of(List.of(1, 2, 3, 4, 5)), Windows.fixed(FIVE, 9));
        assertEquals(List.of(List.of("a"), List.of("b")), Windows.fixed(List.of("a", "b"), 1));
    }

    @Test
    void sliding_windows_move_one_item_at_a_time() {
        assertEquals(List.of(List.of(1, 2, 3), List.of(2, 3, 4), List.of(3, 4, 5)), Windows.sliding(FIVE, 3));
        assertEquals(List.of(List.of(1, 2, 3, 4, 5)), Windows.sliding(FIVE, 5));
        assertEquals(List.of(List.of(1), List.of(2), List.of(3), List.of(4), List.of(5)), Windows.sliding(FIVE, 1));
    }

    @Test
    void a_short_list_gives_one_sliding_window_with_everything() {
        assertEquals(List.of(List.of(1, 2)), Windows.sliding(List.of(1, 2), 3));
    }

    @Test
    void empty_lists_give_no_windows() {
        assertEquals(List.of(), Windows.fixed(List.of(), 3));
        assertEquals(List.of(), Windows.sliding(List.of(), 3));
        assertEquals(List.of(), Windows.movingAverage(List.of(), 3));
    }

    @Test
    void moving_average_uses_full_windows_only() {
        assertEquals(List.of(3.0, 5.0, 7.0), Windows.movingAverage(List.of(2, 4, 6, 8), 2));
        assertEquals(List.of(2.0, 3.0, 4.0), Windows.movingAverage(FIVE, 3));
        assertEquals(List.of(1.5), Windows.movingAverage(List.of(1, 2), 2));
        assertEquals(List.of(), Windows.movingAverage(List.of(1, 2), 3));
    }

    @Test
    void sizes_below_one_are_rejected() {
        assertThrows(IllegalArgumentException.class, () -> Windows.fixed(FIVE, 0));
        assertThrows(IllegalArgumentException.class, () -> Windows.sliding(FIVE, -1));
        assertThrows(IllegalArgumentException.class, () -> Windows.movingAverage(List.of(1), 0));
        assertThrows(IllegalArgumentException.class, () -> Windows.sliding(List.of(), 0));
    }

    @Test
    void windows_are_unmodifiable_copies() {
        List<Integer> input = new ArrayList<>(FIVE);
        List<List<Integer>> fixed = Windows.fixed(input, 2);
        List<List<Integer>> sliding = Windows.sliding(input, 2);
        input.set(0, 99);
        input.add(6);
        assertEquals(List.of(1, 2), fixed.getFirst());
        assertEquals(List.of(1, 2), sliding.getFirst());
        assertEquals(4, sliding.size());
        assertThrows(UnsupportedOperationException.class, () -> fixed.add(List.of()));
        assertThrows(UnsupportedOperationException.class, () -> fixed.getFirst().set(0, 7));
        assertThrows(UnsupportedOperationException.class, () -> sliding.getLast().add(7));
    }
}
