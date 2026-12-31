package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.time.Duration;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import org.junit.jupiter.api.Test;

class RecentFilesGradingTest {
    @Test
    void the_same_as_a_slow_list() {
        Random random = new Random(3);
        for (int round = 0; round < 200; round++) {
            int capacity = random.nextInt(1, 5);
            var recent = new RecentFiles(capacity);
            List<String> order = new ArrayList<>();
            Map<String, String> texts = new HashMap<>();
            for (int step = 0; step < 40; step++) {
                String name = "f" + random.nextInt(7);
                boolean known = order.remove(name);
                if (random.nextBoolean()) {
                    recent.put(name, "text " + step);
                    texts.put(name, "text " + step);
                    order.addFirst(name);
                    if (order.size() > capacity) {
                        order.removeLast();
                    }
                } else if (known) {
                    assertEquals(texts.get(name), recent.get(name));
                    order.addFirst(name);
                } else {
                    assertNull(recent.get(name));
                }
                assertEquals(order, recent.names());
            }
        }
    }

    @Test
    void replacing_a_file_does_not_push_another_one_out() {
        var recent = new RecentFiles(2);
        recent.put("a", "1");
        recent.put("b", "1");
        recent.put("a", "2");
        assertEquals(List.of("a", "b"), recent.names());
        assertEquals("2", recent.get("a"));
        assertEquals("1", recent.get("b"));
    }

    @Test
    void a_capacity_below_one_is_refused() {
        assertThrows(IllegalArgumentException.class, () -> new RecentFiles(0));
    }

    @Test
    void every_step_is_quick_in_a_big_cache() {
        assertTimeoutPreemptively(Duration.ofSeconds(8), () -> {
            var recent = new RecentFiles(200_000);
            String[] names = new String[300_000];
            for (int i = 0; i < names.length; i++) {
                names[i] = "file" + i;
                recent.put(names[i], names[i]);
            }
            // The file in the middle of the order is the slow case of a plain list.
            for (int i = 0; i < 1_000_000; i++) {
                recent.get(names[100_000 + (int) (i * 7919L % 200_000)]);
            }
            assertNull(recent.get(names[99_999]));
            assertEquals(200_000, recent.names().size());
        });
    }

    @Test
    void you_wrote_the_list_yourself() {
        assertNull(new RecentFiles(1).get("a"));
        for (var field : RecentFiles.class.getDeclaredFields()) {
            assertFalse(LinkedHashMap.class.isAssignableFrom(field.getType()), "no LinkedHashMap");
        }
        assertEquals(Object.class, RecentFiles.class.getSuperclass());
    }
}
