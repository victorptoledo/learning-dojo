package dojo.split;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class Stage1DataTest {

    private static String refused(Runnable build) {
        return assertThrows(IllegalArgumentException.class, build::run).getMessage();
    }

    @Test
    void theMonolithOnlyHasATableNobodyWrites() {
        assertEquals(List.of("orphan table: legacy_rates"), Shop.split(Shop.monolith()).dataFindings());
    }

    @Test
    void oneServicePerModuleSharesAWriteAndReadsAcrossServices() {
        assertEquals(List.of(
                "shared write: products written by catalog, inventory",
                "cross read: orders reads customers owned by customers",
                "cross read: payments reads orders owned by orders",
                "cross read: reports reads orders owned by orders",
                "cross read: reports reads payments owned by payments",
                "orphan table: legacy_rates"), Shop.split(Shop.byModule()).dataFindings());
    }

    @Test
    void keepingTheWritersTogetherLeavesOnlyCrossReads() {
        assertEquals(List.of(
                "cross read: checkout reads customers owned by customers",
                "cross read: checkout reads products owned by catalog",
                "cross read: reports reads orders owned by checkout",
                "cross read: reports reads payments owned by checkout",
                "cross read: reports reads products owned by catalog",
                "orphan table: legacy_rates"), Shop.split(Shop.coarse()).dataFindings());
    }

    @Test
    void servicesAreListedInOrderAndModulesAnswerTheirService() {
        Split coarse = Shop.split(Shop.coarse());
        assertEquals(Set.of("catalog", "checkout", "customers", "reports"), coarse.services());
        assertEquals(List.of("catalog", "checkout", "customers", "reports"), List.copyOf(coarse.services()));
        assertEquals("checkout", coarse.service("payments"));
        assertEquals("unknown module billing", refused(() -> coarse.service("billing")));
    }

    @Test
    void theSplitMustPlaceEveryModuleAndOnlyThem() {
        Map<String, String> missing = new HashMap<>(Shop.coarse());
        missing.remove("reports");
        assertEquals("module reports has no service", refused(() -> Shop.split(missing)));

        Map<String, String> extra = new HashMap<>(Shop.coarse());
        extra.put("billing", "checkout");
        assertEquals("unknown module billing", refused(() -> Shop.split(extra)));

        List<Module> twice = List.of(new Module("a", Set.of(), Set.of()), new Module("a", Set.of(), Set.of()));
        assertEquals("duplicate module a", refused(() -> new Split(twice, Map.of("a", "s"))));
    }

    @Test
    void aModuleReadingWhatItsOwnServiceWritesIsFine() {
        List<Module> modules = List.of(
                new Module("a", Set.of("t"), Set.of()),
                new Module("b", Set.of(), Set.of("t")));
        assertEquals(List.of(), new Split(modules, Map.of("a", "s", "b", "s")).dataFindings());
        assertEquals(List.of("cross read: y reads t owned by x"),
                new Split(modules, Map.of("a", "x", "b", "y")).dataFindings());
    }
}
