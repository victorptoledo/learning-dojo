package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class ShortcutsTest {
    @Test
    void one_day_too_long() {
        var shortcuts = new Shortcuts(LocalDate.parse("2031-03-02"), 30);
        var files = Map.of("A.java", "class A {}\n// TEMPORARY until 2031-03-01 (ADR-12, ada): the import is slow\n");
        assertEquals(new Report(List.of("A.java:2: over since 2031-03-01, ask ada"), List.of()), shortcuts.check(files, Set.of(12)));
    }
}
