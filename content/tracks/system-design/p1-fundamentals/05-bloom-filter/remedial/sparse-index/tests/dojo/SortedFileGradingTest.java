package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;
import org.junit.jupiter.api.Test;

class SortedFileGradingTest {
    final Disk disk = new Disk();

    /** The keys b, d, f, h, j, l, n with three in each block: bdf hjl n. */
    SortedFile file() {
        TreeMap<String, String> data = new TreeMap<>();
        for (String key : List.of("n", "b", "d", "f", "h", "j", "l")) {
            data.put(key, key.toUpperCase());
        }
        SortedFile file = SortedFile.write(disk, data, 3);
        data.clear();
        return file;
    }

    void range(String expected, int reads, SortedFile file, String from, String to) {
        disk.reads = 0;
        assertEquals(expected, String.join("", file.range(from, to).stream().map(Map.Entry::getKey).toList()));
        assertEquals(reads, disk.reads, "reads for " + from + " to " + to);
    }

    @Test
    void the_blocks_and_the_index() {
        SortedFile file = file();
        assertEquals(3, disk.size());
        assertEquals(3, file.indexSize());
        assertEquals(List.of("b", "d", "f"), disk.read(0).stream().map(Map.Entry::getKey).toList());
        assertEquals(1, disk.read(2).size());
    }

    @Test
    void every_key_with_one_read() {
        SortedFile file = file();
        for (String key : List.of("b", "d", "f", "h", "j", "l", "n")) {
            disk.reads = 0;
            assertEquals(Optional.of(key.toUpperCase()), file.get(key));
            assertEquals(1, disk.reads, "reads for " + key);
        }
    }

    @Test
    void keys_that_are_not_there() {
        SortedFile file = file();
        for (String key : List.of("a", "c", "g", "z")) {
            disk.reads = 0;
            assertEquals(Optional.empty(), file.get(key));
            assertEquals(key.equals("a") ? 0 : 1, disk.reads, "reads for " + key);
        }
        SortedFile empty = SortedFile.write(new Disk(), new TreeMap<>(), 3);
        assertEquals(Optional.empty(), empty.get("a"));
        assertEquals(List.of(), empty.range("a", "z"));
        assertEquals(0, empty.indexSize());
    }

    @Test
    void ranges_read_only_what_they_need() {
        SortedFile file = file();
        range("dfhj", 2, file, "c", "k");
        range("bdf", 1, file, "a", "h");
        range("bdfh", 2, file, "a", "i");
        range("hjl", 1, file, "h", "n");
        range("n", 1, file, "n", "zz");
        range("", 1, file, "c", "d");
        range("bdfhjln", 3, file, "", "z");
    }

    @Test
    void ranges_with_nothing_in_them() {
        SortedFile file = file();
        range("", 0, file, "a", "b");
        range("", 0, file, "d", "d");
        range("", 0, file, "k", "c");
        range("", 1, file, "x", "z");
    }

    @Test
    void a_large_file_with_a_small_index() {
        TreeMap<String, String> data = new TreeMap<>();
        for (int i = 0; i < 100_000; i++) {
            data.put("%06d".formatted(i), "v" + i);
        }
        SortedFile file = SortedFile.write(disk, data, 500);
        assertEquals(200, file.indexSize());
        assertEquals(Optional.of("v77777"), file.get("077777"));
        assertEquals(1, disk.reads);
    }
}
