package dojo.deps;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import org.junit.jupiter.api.Test;

class Stage1MetricsTest {

    static final String SHOP = String.join("\n",
            "# a small shop",
            "module web abstract=0 total=8",
            "module orders abstract=1 total=10",
            "module billing abstract=2 total=8",
            "module core abstract=3 total=4",
            "",
            "web -> orders",
            "web -> billing",
            "orders -> billing   # invoices",
            "orders -> core",
            "billing -> core",
            "");

    private static List<String> problems(String text) {
        return assertThrows(ArchitectureException.class, () -> Architecture.parse(text)).problems();
    }

    @Test
    void metricsComeByModuleName() {
        assertEquals(List.of("billing", "core", "orders", "web"),
                Architecture.parse(SHOP).metrics().stream().map(ModuleMetrics::name).toList());
    }

    @Test
    void couplingsCountModulesNotLines() {
        var byName = Architecture.parse(SHOP).metrics();
        assertEquals(new ModuleMetrics("billing", 2, 1, 0.333, 0.25, 0.417), byName.get(0));
        assertEquals(new ModuleMetrics("core", 2, 0, 0.0, 0.75, 0.25), byName.get(1));
        assertEquals(new ModuleMetrics("orders", 1, 2, 0.667, 0.1, 0.233), byName.get(2));
        assertEquals(new ModuleMetrics("web", 0, 2, 1.0, 0.0, 0.0), byName.get(3));
    }

    @Test
    void aRepeatedDependencyCountsOnce() {
        var metrics = Architecture.parse("module a abstract=0 total=1\nmodule b abstract=1 total=1\na -> b\na->b\n").metrics();
        assertEquals(new ModuleMetrics("a", 0, 1, 1.0, 0.0, 0.0), metrics.get(0));
        assertEquals(new ModuleMetrics("b", 1, 0, 0.0, 1.0, 0.0), metrics.get(1));
    }

    @Test
    void aModuleWithNoDependenciesHasInstabilityZero() {
        var metrics = Architecture.parse("module lonely abstract=1 total=2\n").metrics();
        assertEquals(List.of(new ModuleMetrics("lonely", 0, 0, 0.0, 0.5, 0.5)), metrics);
    }

    @Test
    void everyProblemAtOnce() {
        assertEquals(List.of(
                "line 2: module a is declared twice",
                "line 3: c needs 1 <= total and abstract <= total",
                "line 4: d needs 1 <= total and abstract <= total",
                "line 5: a depends on itself",
                "line 6: cannot read 'a => b'",
                "line 7: unknown module x",
                "line 8: unknown module y",
                "line 8: unknown module z"),
                problems(String.join("\n",
                        "module a abstract=0 total=1",
                        "module a abstract=0 total=2",
                        "module c abstract=0 total=0",
                        "module d abstract=3 total=2",
                        "a -> a",
                        "a => b",
                        "a -> x",
                        "y -> z")));
    }

    @Test
    void anEmptyDescription() {
        assertEquals(List.of("no modules"), problems("# nothing\n\n"));
    }

    @Test
    void theExceptionKeepsItsProblems() {
        var error = new ArchitectureException(List.of("one", "two"));
        assertEquals(List.of("one", "two"), error.problems());
    }
}
