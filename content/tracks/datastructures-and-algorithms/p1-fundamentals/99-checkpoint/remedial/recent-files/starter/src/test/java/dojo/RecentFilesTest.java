package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import java.util.List;
import org.junit.jupiter.api.Test;

class RecentFilesTest {
    @Test
    void the_file_used_longest_ago_goes() {
        var recent = new RecentFiles(2);
        recent.put("a.txt", "A");
        recent.put("b.txt", "B");
        assertEquals("A", recent.get("a.txt"));
        recent.put("c.txt", "C");
        assertNull(recent.get("b.txt"));
        assertEquals(List.of("c.txt", "a.txt"), recent.names());
    }
}
