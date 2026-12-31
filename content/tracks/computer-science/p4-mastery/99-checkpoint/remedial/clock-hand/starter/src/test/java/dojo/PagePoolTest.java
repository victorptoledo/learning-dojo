package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;

import java.util.List;
import org.junit.jupiter.api.Test;

class PagePoolTest {
    @Test
    void the_second_time_it_is_in_memory() {
        Disk disk = new Disk();
        PagePool pool = new PagePool(disk, 2);
        Page first = pool.pin(7);
        pool.unpin(7, false);
        assertSame(first, pool.pin(7));
        assertEquals(List.of("read 7"), disk.log);
    }
}
