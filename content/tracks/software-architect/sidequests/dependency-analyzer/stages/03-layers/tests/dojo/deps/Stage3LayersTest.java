package dojo.deps;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import org.junit.jupiter.api.Test;

class Stage3LayersTest {

    private static final String LAYERS = String.join("\n",
            "layer web: web",
            "layer app: orders billing",
            "layer domain: core",
            "");

    private static Architecture parse(String... lines) {
        return Architecture.parse(String.join("\n", lines) + "\n");
    }

    @Test
    void noLayerLinesMeansNoLayerRules() {
        assertEquals(List.of(), Architecture.parse(Stage1MetricsTest.SHOP).layerViolations());
    }

    @Test
    void theShopRespectsItsLayers() {
        assertEquals(List.of(), Architecture.parse(Stage1MetricsTest.SHOP + LAYERS).layerViolations());
    }

    @Test
    void anUpwardDependencyIsAViolation() {
        var architecture = Architecture.parse(Stage1MetricsTest.SHOP + LAYERS + "core -> orders\n");
        assertEquals(List.of("core (domain) depends on orders (app): a lower layer depends on a higher one"),
                architecture.layerViolations());
    }

    @Test
    void dependenciesInsideALayerAreFine() {
        assertEquals(List.of(), Architecture.parse(Stage1MetricsTest.SHOP + LAYERS).layerViolations());
    }

    @Test
    void relaxedLayersMaySkipStrictOnesMayNot() {
        String skip = Stage1MetricsTest.SHOP + LAYERS + "web -> core\n";
        assertEquals(List.of(), Architecture.parse(skip).layerViolations());
        assertEquals(List.of("web (web) skips app to depend on core (domain)"),
                Architecture.parse(skip + "layers strict\n").layerViolations());
    }

    @Test
    void modulesOutsideEveryLayerAreReportedLast() {
        var architecture = parse(
                "module a abstract=0 total=1", "module b abstract=0 total=1", "module c abstract=0 total=1",
                "layer top: a", "layer bottom: b", "b -> a", "c -> a");
        assertEquals(List.of("b (bottom) depends on a (top): a lower layer depends on a higher one", "c is in no layer"),
                architecture.layerViolations());
    }

    @Test
    void layerProblemsAreParseProblems() {
        var problems = assertThrows(ArchitectureException.class, () -> parse(
                "module a abstract=0 total=1", "module b abstract=0 total=1",
                "layer top: a ghost", "layer top: b", "layer low: a")).problems();
        assertEquals(List.of(
                "line 3: unknown module ghost",
                "line 4: layer top is declared twice",
                "line 5: a is already in layer top"), problems);
    }

    @Test
    void layersAreListedTopFirst() {
        assertEquals(List.of("web", "app", "domain"), Architecture.parse(Stage1MetricsTest.SHOP + LAYERS).layers());
    }
}
