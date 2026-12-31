package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class CompactionTest {
    @Test
    void the_newest_value_wins() {
        List<Entry> newer = List.of(new Entry("b", "2"));
        List<Entry> older = List.of(new Entry("a", "1"), new Entry("b", "1"));
        List<Entry> merged = new ArrayList<>();
        Compaction.merge(List.of(newer.iterator(), older.iterator()), true).forEachRemaining(merged::add);
        assertEquals(List.of(new Entry("a", "1"), new Entry("b", "2")), merged);
    }
}
