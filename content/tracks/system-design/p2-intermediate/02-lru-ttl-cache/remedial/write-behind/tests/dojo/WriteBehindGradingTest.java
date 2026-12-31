package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class WriteBehindGradingTest {
    static class Database implements Store {
        final Map<String, String> rows = new HashMap<>();
        final List<String> log = new ArrayList<>();
        boolean down;

        @Override
        public Optional<String> load(String key) {
            log.add("load " + key);
            return Optional.ofNullable(rows.get(key));
        }

        @Override
        public void saveAll(Map<String, String> values) {
            if (down) {
                throw new IllegalStateException("database is down");
            }
            log.add("save " + values);
            rows.putAll(values);
        }
    }

    final Database db = new Database();
    final WriteBehind cache = new WriteBehind(db, 3);

    @Test
    void a_full_batch_writes_itself() {
        cache.put("a", "1");
        cache.put("b", "1");
        cache.put("a", "2");
        cache.put("b", "2");
        assertEquals(2, cache.dirty());
        assertEquals(List.of(), db.log);
        cache.put("c", "1");
        assertEquals(List.of("save {a=2, b=2, c=1}"), db.log);
        assertEquals(0, cache.dirty());
        assertEquals(0, cache.flush());
        assertEquals(1, db.log.size(), "there was nothing to write");
    }

    @Test
    void the_order_is_that_of_becoming_dirty() {
        cache.put("z", "1");
        cache.put("a", "1");
        cache.put("z", "2");
        assertEquals(2, cache.flush());
        cache.put("a", "3");
        cache.put("z", "3");
        cache.flush();
        assertEquals(List.of("save {z=2, a=1}", "save {a=3, z=3}"), db.log);
    }

    @Test
    void reading_through_the_cache() {
        db.rows.put("a", "old");
        assertEquals(Optional.of("old"), cache.get("a"));
        assertEquals(Optional.of("old"), cache.get("a"));
        assertEquals(List.of("load a"), db.log);
        assertEquals(Optional.empty(), cache.get("x"));
        db.rows.put("x", "now");
        assertEquals(Optional.of("now"), cache.get("x"));
    }

    @Test
    void the_newest_value_wins_everywhere() {
        db.rows.put("a", "old");
        cache.get("a");
        cache.put("a", "new");
        assertEquals(Optional.of("new"), cache.get("a"));
        cache.flush();
        assertEquals(Optional.of("new"), cache.get("a"));
        assertEquals(List.of("load a", "save {a=new}"), db.log);
    }

    @Test
    void the_same_value_is_no_change() {
        cache.put("a", "1");
        cache.flush();
        cache.put("a", "1");
        assertEquals(0, cache.dirty());
        cache.put("a", "2");
        cache.put("a", "1");
        assertEquals(1, cache.dirty());
    }

    @Test
    void a_failed_save_loses_nothing() {
        cache.put("a", "1");
        cache.put("b", "1");
        db.down = true;
        assertThrows(IllegalStateException.class, cache::flush);
        assertEquals(2, cache.dirty());
        cache.put("a", "2");
        assertThrows(IllegalStateException.class, () -> cache.put("c", "1"));
        assertEquals(Optional.of("1"), cache.get("c"));
        db.down = false;
        assertEquals(3, cache.flush());
        assertEquals(Map.of("a", "2", "b", "1", "c", "1"), db.rows);
    }
}
