package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class ShortcutsGradingTest {
    static final String FORM = ": write \"// TEMPORARY until YYYY-MM-DD (ADR-N, owner): reason\"";
    final Shortcuts shortcuts = new Shortcuts(LocalDate.parse("2031-03-01"), 7);

    static String comment(String date, int adr) {
        return "// TEMPORARY until " + date + " (ADR-" + adr + ", ada): x";
    }

    @Test
    void all_parts() {
        String source = "int a = 1; //  TEMPORARY  until 2031-03-01(ADR-7 , Team Blue ) :  old: (table) \r\n\n\t" + comment("2032-02-29", 12) + "\n";
        assertEquals(List.of(new Shortcut("B.java", 1, LocalDate.parse("2031-03-01"), 7, "Team Blue", "old: (table)"),
                new Shortcut("B.java", 3, LocalDate.parse("2032-02-29"), 12, "ada", "x")), shortcuts.find("B.java", source));
    }

    @Test
    void what_is_no_shortcut() {
        String source = """
                // a temporary thing
                int TEMPORARY = 1; // fine
                String s = "http://TEMPORARY"; // "TEMPORARILY"
                String t = "\\"// TEMPORARY";
                int half = TEMPORARY / 2;
                """;
        assertEquals(List.of(), shortcuts.find("C.java", source));
    }

    @Test
    void wrong_comments() {
        for (String text : List.of("// TEMPORARY", "// TEMPORARY until the release (ADR-1, ada): x", "// TEMPORARY until 2031-02-30 (ADR-1, ada): x",
                "// TEMPORARY until 2031-02-01 (ADR-1, ada):  ", "// TEMPORARY until 2031-02-01 (ADR-1): x", "// TEMPORARY until 2031-02-01 (12, ada): x",
                "// TEMPORARY until 2031-02-01 (ADR-1, ): x", "x(\"a // b\"); // TODO TEMPORARY until 2031-02-01 (ADR-1, ada): x")) {
            var e = assertThrows(IllegalArgumentException.class, () -> shortcuts.find("D.java", "\n" + text), text);
            assertEquals("D.java:2" + FORM, e.getMessage());
        }
    }

    @Test
    void the_exact_days() {
        var files = Map.of("A.java", String.join("\n", comment("2031-02-28", 1), comment("2031-03-01", 1), comment("2031-03-08", 1), comment("2031-03-09", 1)));
        assertEquals(new Report(List.of("A.java:1: over since 2031-02-28, ask ada"), List.of("A.java:2: ends in 0 days, ask ada", "A.java:3: ends in 7 days, ask ada")),
                shortcuts.check(files, Set.of(1)));
    }

    @Test
    void sorted_by_file_and_line() {
        var files = Map.of("B.java", "\n".repeat(8) + comment("2031-01-01", 5) + "\n// TEMPORARY\n" + comment("2033-01-01", 5), "A.java", comment("2030-01-01", 1));
        assertEquals(new Report(List.of("A.java:1: over since 2030-01-01, ask ada", "B.java:9: over since 2031-01-01, ask ada", "B.java:9: there is no ADR-5",
                "B.java:10" + FORM, "B.java:11: there is no ADR-5"), List.of()), shortcuts.check(files, Set.of(1)));
        assertEquals(new Report(List.of(), List.of()), shortcuts.check(Map.of(), Set.of()));
    }
}
