package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class LastFewGradingTest {
    @Test
    void the_same_as_the_end_of_a_long_list() {
        for (int capacity = 1; capacity <= 5; capacity++) {
            var last = new LastFew<Integer>(capacity);
            List<Integer> all = new ArrayList<>();
            assertEquals(List.of(), last.toList());
            for (int i = 0; i < 17; i++) {
                last.add(i);
                all.add(i);
                List<Integer> end = all.subList(Math.max(0, all.size() - capacity), all.size());
                assertEquals(end, last.toList());
                assertEquals(end.size(), last.size());
                for (int at = 0; at < end.size(); at++) {
                    assertEquals(end.get(at), last.get(at));
                }
            }
        }
    }

    @Test
    void an_index_outside_is_refused_even_when_the_array_has_room() {
        var last = new LastFew<String>(3);
        last.add("a");
        assertEquals("a", last.get(0));
        assertThrows(IndexOutOfBoundsException.class, () -> last.get(1));
        assertThrows(IndexOutOfBoundsException.class, () -> last.get(-1));
    }

    @Test
    void a_capacity_below_one_is_refused() {
        assertThrows(IllegalArgumentException.class, () -> new LastFew<String>(0));
        assertThrows(IllegalArgumentException.class, () -> new LastFew<String>(-1));
    }

    @Test
    void adding_does_not_move_the_others() {
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> {
            var last = new LastFew<Integer>(1_000_000);
            for (int i = 0; i < 5_000_000; i++) {
                last.add(i);
            }
            assertEquals(4_000_000, last.get(0));
            assertEquals(4_999_999, last.get(999_999));
        });
    }
}
