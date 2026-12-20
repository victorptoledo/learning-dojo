package dojo.guard;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.guard.Evaluation.Decision;
import dojo.guard.Evaluation.Scenario;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class Stage5EvaluationTest {

    static Evaluation shop() {
        Evaluation e = new Evaluation();
        e.scenario(new Scenario("S1", "performance", "Checkout answers in 300 ms at 500 rps", 'H', 'M'));
        e.scenario(new Scenario("S2", "availability", "A zone outage loses no orders", 'H', 'H'));
        e.scenario(new Scenario("S3", "modifiability", "A new payment method ships in two weeks", 'M', 'L'));
        e.scenario(new Scenario("S4", "security", "Card data never reaches our servers", 'H', 'L'));
        e.scenario(new Scenario("S5", "performance", "Search answers in 1 s", 'M', 'H'));
        e.scenario(new Scenario("S6", "availability", "Admin may be down at night", 'L', 'L'));
        e.decision(new Decision("D1", "Synchronous replication across zones", Map.of("S2", 1, "S1", -1)));
        e.decision(new Decision("D2", "Payment adapters behind a port", Map.of("S3", 1)));
        e.decision(new Decision("D3", "Cache the catalogue", Map.of("S1", 1, "S5", 1)));
        e.decision(new Decision("D4", "Hosted payment page", Map.of("S4", 1, "S3", -1)));
        return e;
    }

    @Test
    void theUtilityTreeIsPrioritised() {
        assertEquals(Map.of(
                "availability", List.of("(H,H) S2", "(L,L) S6"),
                "modifiability", List.of("(M,L) S3"),
                "performance", List.of("(H,M) S1", "(M,H) S5"),
                "security", List.of("(H,L) S4")), shop().utilityTree());
        assertEquals(List.of("availability", "modifiability", "performance", "security"), List.copyOf(shop().utilityTree().keySet()));
    }

    @Test
    void risksAreImportantScenariosLeftUnsupportedOrHurt() {
        Evaluation e = shop();
        e.scenario(new Scenario("S7", "observability", "An incident is traced in 10 minutes", 'H', 'M'));
        assertEquals(List.of(
                "S1 (performance) is hurt by D1",
                "S7 (observability) has no decision supporting it"), e.risks());
    }

    @Test
    void tradeoffPointsTouchAttributesInOppositeWays() {
        assertEquals(List.of(
                "D1 Synchronous replication across zones: favours availability over performance",
                "D4 Hosted payment page: favours security over modifiability"), shop().tradeoffs());
    }

    @Test
    void sensitivityPointsAreScenariosOneDecisionControls() {
        assertEquals(List.of("D1 alone decides S2", "D3 alone decides S5", "D4 alone decides S4"), shop().sensitivityPoints());
    }

    @Test
    void inputIsValidated() {
        Evaluation e = shop();
        assertThrows(IllegalArgumentException.class, () -> new Scenario("S9", "x", "y", 'X', 'H'));
        assertThrows(IllegalArgumentException.class, () -> e.scenario(new Scenario("S1", "x", "y", 'H', 'H')));
        assertThrows(IllegalArgumentException.class, () -> e.decision(new Decision("D9", "x", Map.of("S99", 1))));
        assertThrows(IllegalArgumentException.class, () -> new Decision("D9", "x", Map.of("S1", 2)));
    }
}
