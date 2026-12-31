package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class LastFewTest {
    @Test
    void the_oldest_value_leaves() {
        var last = new LastFew<String>(3);
        for (String line : List.of("a", "b", "c", "d")) {
            last.add(line);
        }
        assertEquals(List.of("b", "c", "d"), last.toList());
        assertEquals("b", last.get(0));
    }
}
