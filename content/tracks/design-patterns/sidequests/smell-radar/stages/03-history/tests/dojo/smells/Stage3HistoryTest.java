package dojo.smells;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class Stage3HistoryTest {

    static Commit c(String id, String... classes) {
        return new Commit(id, List.of(classes));
    }

    static final List<Commit> LOG = List.of(
            c("a1", "Order", "OrderDto", "OrderMapper"),
            c("a2", "Order", "OrderDto"),
            c("a3", "Order", "Invoice"),
            c("a4", "Order", "OrderDto", "OrderMapper", "Invoice", "Tax", "Report"),
            c("a5", "Tax"),
            c("a6", "Order", "Order", "OrderDto"));

    @Test
    void churnCountsCommitsNotMentions() {
        assertEquals(Map.of("Order", 5, "OrderDto", 4, "OrderMapper", 2, "Invoice", 2, "Tax", 2, "Report", 1), History.churn(LOG));
    }

    @Test
    void shotgunSurgeryCommits() {
        assertEquals(List.of("a4"), History.shotgun(LOG, 4));
        assertEquals(List.of("a1", "a4"), History.shotgun(LOG, 2));
        assertEquals(List.of(), History.shotgun(List.of(c("x", "A", "A", "A")), 1));
    }

    @Test
    void classesThatChangeTogether() {
        assertEquals(List.of(
                new History.Coupling("Order", "OrderDto", 4, 1.0),
                new History.Coupling("Invoice", "Order", 2, 1.0),
                new History.Coupling("Order", "OrderMapper", 2, 1.0),
                new History.Coupling("OrderDto", "OrderMapper", 2, 1.0)), History.changeCoupling(LOG, 2, 0.8));
    }

    @Test
    void confidenceIsOverTheLessChangedClass() {
        List<History.Coupling> all = History.changeCoupling(LOG, 1, 0.0);
        assertEquals(true, all.contains(new History.Coupling("Order", "Tax", 1, 0.5)));
        assertEquals(true, all.contains(new History.Coupling("Report", "Tax", 1, 1.0)));
        assertEquals(15, all.size());
    }
}
