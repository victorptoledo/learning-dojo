package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class WorkTest {
    @Test
    void nothing_changes_before_the_commit() {
        Item pen = new Item(1, "pen", 5);
        Table table = new Table(pen);
        Work work = new Work(table);
        work.save(work.get(1).orElseThrow().withStock(4));
        assertEquals(List.of(pen), table.all());
        work.commit();
        assertEquals(List.of(pen.withStock(4)), table.all());
    }
}
