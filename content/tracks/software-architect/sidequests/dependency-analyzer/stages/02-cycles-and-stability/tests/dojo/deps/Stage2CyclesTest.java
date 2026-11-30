package dojo.deps;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class Stage2CyclesTest {

    private static Architecture parse(String... lines) {
        return Architecture.parse(String.join("\n", lines) + "\n");
    }

    private static String modules(String... names) {
        StringBuilder text = new StringBuilder();
        for (String name : names) {
            text.append("module ").append(name).append(" abstract=0 total=1\n");
        }
        return text.toString();
    }

    @Test
    void anAcyclicGraphHasNoCycles() {
        assertEquals(List.of(), Architecture.parse(Stage1MetricsTest.SHOP).cycles());
    }

    @Test
    void aTwoModuleCycle() {
        var architecture = parse(modules("orders", "billing"), "orders -> billing", "billing -> orders");
        assertEquals(List.of(List.of("billing", "orders")), architecture.cycles());
    }

    @Test
    void cyclesAreComponentsSortedInsideAndByFirstName() {
        var architecture = parse(modules("a", "b", "c", "d", "e", "f", "g"),
                "f -> g", "g -> e", "e -> f",
                "c -> a", "a -> b", "b -> c", "b -> a",
                "a -> d", "d -> e");
        assertEquals(List.of(List.of("a", "b", "c"), List.of("e", "f", "g")), architecture.cycles());
    }

    @Test
    void aLongCycleThroughManyModules() {
        var architecture = parse(modules("m1", "m2", "m3", "m4", "m5"),
                "m1 -> m2", "m2 -> m3", "m3 -> m4", "m4 -> m5", "m5 -> m1");
        assertEquals(List.of(List.of("m1", "m2", "m3", "m4", "m5")), architecture.cycles());
    }

    @Test
    void theShopFollowsTheStableDependenciesPrinciple() {
        assertEquals(List.of(), Architecture.parse(Stage1MetricsTest.SHOP).stableDependencyViolations());
    }

    @Test
    void dependingOnALessStableModuleIsAViolation() {
        // hub: Ca 3, Ce 1 -> 0.25; leafy: Ca 1, Ce 2 -> 0.667; the rest point the stable way.
        var architecture = parse(modules("z1", "z2", "z3", "hub", "leafy", "t1", "t2"),
                "z1 -> hub", "z2 -> hub", "z3 -> hub", "hub -> leafy", "leafy -> t1", "leafy -> t2");
        assertEquals(List.of("hub (I=0.250) depends on less stable leafy (I=0.667)"),
                architecture.stableDependencyViolations());
    }

    @Test
    void dependingOnAStablerModuleIsFine() {
        assertEquals(List.of(), parse(modules("a", "b"), "a -> b").stableDependencyViolations());
    }

    @Test
    void violationsComeInTheOrderOfTheDependencies() {
        var architecture = parse(modules("domain", "adapter", "app", "shared"),
                "app -> domain", "domain -> adapter", "adapter -> shared", "shared -> app");
        // domain: Ca 1 (app) Ce 1 -> 0.5; adapter: 0.5; shared: 0.5; app: 0.5: all equal, no violation.
        assertEquals(List.of(), architecture.stableDependencyViolations());
        var skewed = parse(modules("core", "lib", "ui", "api"),
                "ui -> core", "api -> core", "core -> lib", "lib -> ui");
        // core: Ca 2, Ce 1 -> 0.333; lib: Ca 1, Ce 1 -> 0.5; ui: Ca 1, Ce 1 -> 0.5; api: Ca 0, Ce 1 -> 1.
        assertEquals(List.of("core (I=0.333) depends on less stable lib (I=0.500)"), skewed.stableDependencyViolations());
    }
}
