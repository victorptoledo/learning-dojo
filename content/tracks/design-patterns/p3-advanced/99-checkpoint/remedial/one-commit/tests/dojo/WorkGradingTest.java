package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class WorkGradingTest {
    static final Item PEN = new Item(1, "pen", 5);
    static final Item CUP = new Item(2, "cup", 5);
    static final Item MAP = new Item(3, "map", 5);

    final Table table = new Table(PEN, CUP);
    final Work work = new Work(table);

    List<String> changes() {
        return table.log.stream().filter(line -> !line.startsWith("read")).toList();
    }

    @Test
    void the_work_sees_its_own_changes() {
        work.save(PEN.withStock(1));
        work.save(MAP);
        work.delete(2);
        assertEquals(Optional.of(PEN.withStock(1)), work.get(1));
        assertEquals(Optional.of(MAP), work.get(3));
        assertEquals(Optional.empty(), work.get(2));
        assertEquals(List.of(PEN, CUP), table.all());
    }

    @Test
    void each_id_is_read_once() {
        for (int i = 0; i < 3; i++) {
            assertEquals(Optional.of(PEN), work.get(1));
            assertEquals(Optional.empty(), work.get(9));
        }
        assertEquals(List.of("read 1", "read 9"), table.log);
    }

    @Test
    void the_commit_writes_in_order_and_only_real_changes() {
        work.save(MAP);
        work.delete(9);
        work.save(CUP);
        work.save(PEN.withStock(1));
        work.save(PEN.withStock(2));
        work.commit();
        assertEquals(List.of("write 1", "write 3"), changes());
        assertEquals(List.of(PEN.withStock(2), CUP, MAP), table.all());
        work.commit();
        assertEquals(2, changes().size(), "the second commit has nothing to do");
    }

    @Test
    void saving_after_deleting_and_back() {
        work.delete(1);
        work.save(PEN.withStock(9));
        work.save(CUP.withStock(9));
        work.delete(2);
        work.commit();
        assertEquals(List.of(PEN.withStock(9)), table.all());
    }

    @Test
    void after_a_commit_the_table_is_read_again() {
        work.get(1);
        work.commit();
        table.write(PEN.withStock(7));
        assertEquals(Optional.of(PEN.withStock(7)), work.get(1));
    }

    @Test
    void all_or_nothing_and_a_second_try() {
        work.save(PEN.withStock(1));
        work.delete(2);
        work.save(MAP);
        work.save(new Item(4, "lamp", 1));
        table.failOn = 4;
        assertEquals("the disk is full", assertThrows(IllegalStateException.class, work::commit).getMessage());
        assertEquals(List.of(PEN, CUP), table.all(), "the first changes were not taken back");
        assertEquals(Optional.of(MAP), work.get(3), "the changes are still noted");
        work.commit();
        assertEquals(List.of(PEN.withStock(1), MAP, new Item(4, "lamp", 1)), table.all());
    }
}
