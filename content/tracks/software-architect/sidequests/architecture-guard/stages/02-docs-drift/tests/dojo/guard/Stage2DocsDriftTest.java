package dojo.guard;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.guard.DocsDrift.Edge;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class Stage2DocsDriftTest {

    static final String DSL = """
            // containers of the shop
            web -> api "Calls" "JSON/HTTPS"
              api -> db "Reads and writes" "JDBC"

            api -> legacy-erp "Sends invoices"
            worker -> db "Archives orders"
            """;

    @Test
    void relationsAreReadFromTheDsl() {
        Map<Edge, String> relations = DocsDrift.parseRelations(DSL);
        assertEquals(List.of(new Edge("web", "api"), new Edge("api", "db"), new Edge("api", "legacy-erp"), new Edge("worker", "db")),
                List.copyOf(relations.keySet()));
        assertEquals("Sends invoices", relations.get(new Edge("api", "legacy-erp")));
    }

    @Test
    void badLinesSayWhere() {
        IllegalArgumentException e = assertThrows(IllegalArgumentException.class,
                () -> DocsDrift.parseRelations("web -> api \"Calls\"\napi => db \"x\""));
        assertEquals("line 2: expected a -> b \"description\"", e.getMessage());
        e = assertThrows(IllegalArgumentException.class, () -> DocsDrift.parseRelations("a -> b \"x\"\na -> b \"y\""));
        assertEquals("line 2: a -> b is already documented", e.getMessage());
        assertThrows(IllegalArgumentException.class, () -> DocsDrift.parseRelations("a -> b"));
    }

    @Test
    void theCodeAndTheDiagramAreCompared() {
        Set<Edge> actual = Set.of(new Edge("web", "api"), new Edge("api", "db"), new Edge("api", "cache"),
                new Edge("worker", "db"), new Edge("api", "logging"));
        assertEquals(List.of(
                "stale: api -> legacy-erp (\"Sends invoices\")",
                "undocumented: api -> cache"), DocsDrift.compare(DocsDrift.parseRelations(DSL), actual, Set.of("logging")));
        assertEquals(List.of(), DocsDrift.compare(Map.of(), Set.of(), Set.of()));
    }

    @Test
    void arc42IsCheckedForItsReaders() {
        Map<Integer, String> doc = Map.of(1, "Sell books online; top goals: availability, time to market",
                3, "See the context diagram", 4, "Modular monolith on PostgreSQL", 5, "TODO", 9, "docs/adr",
                7, " ", 10, "Scenarios Q1-Q6", 11, "tbd");
        assertEquals(List.of(
                "section 5 (building block view) is missing for developer",
                "section 8 (crosscutting concepts) is missing for developer",
                "section 12 (glossary) is missing for developer"), DocsDrift.arc42Gaps(doc, "developer"));
        assertEquals(List.of(
                "section 7 (deployment view) is missing for operations",
                "section 8 (crosscutting concepts) is missing for operations",
                "section 11 (risks and technical debt) is missing for operations"), DocsDrift.arc42Gaps(doc, "operations"));
        assertEquals(List.of(
                "section 2 (constraints) is missing for management",
                "section 11 (risks and technical debt) is missing for management"), DocsDrift.arc42Gaps(doc, "management"));
        assertThrows(IllegalArgumentException.class, () -> DocsDrift.arc42Gaps(doc, "lawyers"));
    }
}
