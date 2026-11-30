package dojo.split;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class Stage4AdvisorTest {

    private static Map<String, Map<String, String>> candidates() {
        Map<String, Map<String, String>> candidates = new LinkedHashMap<>();
        candidates.put("by-module", Shop.byModule());
        candidates.put("coarse", Shop.coarse());
        candidates.put("monolith", Shop.monolith());
        return candidates;
    }

    @Test
    void acceptedSplitsComeFirstOrderedByRemoteCalls() {
        List<Ranking> ranking = Split.rank(candidates(), Shop.MODULES, Stage2CallsTest.CALLS,
                List.of(Stage3FlowsTest.CHECKOUT), Stage3FlowsTest.availability(), 65);
        assertEquals(List.of(
                new Ranking("monolith", true, List.of(), 0, 40),
                new Ranking("coarse", true, List.of(), 9, 60),
                new Ranking("by-module", false, List.of(
                        "shared write: products written by catalog, inventory",
                        "flow checkout takes 70 ms, over 65"), 13, 70)), ranking);
    }

    @Test
    void aTighterBudgetRejectsMoreSplits() {
        List<Ranking> ranking = Split.rank(candidates(), Shop.MODULES, Stage2CallsTest.CALLS,
                List.of(Stage3FlowsTest.CHECKOUT), Stage3FlowsTest.availability(), 50);
        assertEquals(List.of("monolith", "coarse", "by-module"), ranking.stream().map(Ranking::name).toList());
        assertEquals(List.of("flow checkout takes 60 ms, over 50"), ranking.get(1).reasons());
        assertEquals(false, ranking.get(1).accepted());
    }

    @Test
    void tiesAreBrokenByLatencyThenName() {
        Map<String, Map<String, String>> candidates = new LinkedHashMap<>();
        candidates.put("zeta", Shop.coarse());
        candidates.put("alpha", Shop.coarse());
        List<Ranking> ranking = Split.rank(candidates, Shop.MODULES, Stage2CallsTest.CALLS,
                List.of(Stage3FlowsTest.CHECKOUT), Stage3FlowsTest.availability(), 100);
        assertEquals(List.of("alpha", "zeta"), ranking.stream().map(Ranking::name).toList());
    }

    @Test
    void theWorstFlowIsReported() {
        Flow quick = new Flow("lookup", "orders", List.of(new Flow.Step("orders", "catalog", 1)));
        List<Ranking> ranking = Split.rank(Map.of("coarse", Shop.coarse()), Shop.MODULES, List.of(),
                List.of(quick, Stage3FlowsTest.CHECKOUT), Stage3FlowsTest.availability(), 100);
        assertEquals(new Ranking("coarse", true, List.of(), 0, 60), ranking.get(0));
    }
}
