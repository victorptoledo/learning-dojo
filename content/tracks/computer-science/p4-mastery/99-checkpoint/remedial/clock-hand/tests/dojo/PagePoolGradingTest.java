package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import org.junit.jupiter.api.Test;

class PagePoolGradingTest {
    final Disk disk = new Disk();
    final PagePool pool = new PagePool(disk, 3);

    void use(int... ids) {
        for (int id : ids) {
            pool.pin(id);
            pool.unpin(id, false);
        }
    }

    void log(String expected) {
        assertEquals(expected, String.join(", ", disk.log).replace("read ", "r").replace("write ", "w"));
        disk.log.clear();
    }

    @Test
    void the_hand_goes_around() {
        use(1, 2, 3, 1, 2);
        log("r1, r2, r3");
        // All bits are set: the hand clears them all and takes frame 0.
        use(4);
        use(2);
        log("r4");
        // Page 2 was used again and stays, page 3 goes.
        use(5);
        use(2, 4);
        log("r5");
    }

    @Test
    void the_hand_stays_behind_the_victim() {
        use(1, 2, 3, 4);
        use(5);
        use(6);
        log("r1, r2, r3, r4, r5, r6");
        use(4, 5, 6);
        log("");
        use(1);
        use(5, 6);
        log("r1");
    }

    @Test
    void pinned_pages_stay() {
        pool.pin(1);
        pool.pin(1);
        use(2);
        pool.pin(3);
        use(4, 5);
        log("r1, r2, r3, r4, r5");
        pool.unpin(1, false);
        use(6);
        pool.pin(1);
        log("r6");
    }

    @Test
    void no_room_at_all() {
        pool.pin(1);
        pool.pin(2);
        pool.pin(3);
        assertEquals("all pages are pinned", assertThrows(IllegalStateException.class, () -> pool.pin(4)).getMessage());
        log("r1, r2, r3");
        pool.unpin(2, false);
        pool.pin(4);
        log("r4");
        assertThrows(IllegalStateException.class, () -> pool.unpin(2, false));
        pool.unpin(4, false);
        assertThrows(IllegalStateException.class, () -> pool.unpin(4, false));
    }

    @Test
    void changes_reach_the_disk_once() {
        pool.pin(1).data[0] = 42;
        pool.pin(1);
        pool.unpin(1, true);
        pool.unpin(1, false);
        use(2, 3);
        disk.log.clear();
        use(4);
        log("w1, r4");
        use(5, 6);
        log("r5, r6");
        assertEquals(42, pool.pin(1).data[0]);
        log("r1");
    }

    @Test
    void flush_writes_dirty_pages_and_keeps_them() {
        for (int id : new int[] {9, 8, 7}) {
            pool.pin(id).data[1] = id;
            pool.unpin(id, id != 8);
        }
        disk.log.clear();
        pool.flush();
        log("w9, w7");
        pool.flush();
        use(9, 8, 7);
        log("");
        assertEquals(List.of(7, 9), List.of(pool.pin(7).data[1], pool.pin(9).data[1]));
        assertEquals(9, disk.read(9).data[1]);
    }
}
