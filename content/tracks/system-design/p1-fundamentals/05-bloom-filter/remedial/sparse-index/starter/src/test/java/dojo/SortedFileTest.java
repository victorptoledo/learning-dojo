package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;
import org.junit.jupiter.api.Test;

class SortedFileTest {
    @Test
    void one_read_is_enough() {
        Disk disk = new Disk();
        var file = SortedFile.write(disk, new TreeMap<>(Map.of("ant", "1", "bee", "2", "cat", "3", "dog", "4")), 2);
        assertEquals(Optional.of("4"), file.get("dog"));
        assertEquals(1, disk.reads);
    }
}
