package dojo.guard;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

class Stage2StranglerTest {

    @Test
    void bucketsAreStable() {
        assertEquals(Math.floorMod("ana".hashCode(), 100), Strangler.bucket("ana"));
        assertEquals(Strangler.bucket("user-42"), Strangler.bucket("user-42"));
        for (String id : List.of("a", "bb", "user-1", "x".repeat(40))) {
            int b = Strangler.bucket(id);
            assertTrue(b >= 0 && b < 100);
        }
    }

    @Test
    void routingByLongestPrefixAndPercentage() {
        Strangler s = new Strangler();
        s.setRollout("/orders", 100);
        s.setRollout("/orders/export", 0);
        s.setRollout("/invoices", 30);
        assertEquals("new", s.route("/orders", "ana"));
        assertEquals("new", s.route("/orders/42", "ana"));
        assertEquals("legacy", s.route("/orders/export/csv", "ana"));
        assertEquals("legacy", s.route("/ordersx", "ana"));
        assertEquals("legacy", s.route("/catalog", "ana"));
        int moved = 0;
        for (int i = 0; i < 1000; i++) {
            String user = "user-" + i;
            String where = s.route("/invoices/1", user);
            assertEquals(Strangler.bucket(user) < 30 ? "new" : "legacy", where);
            if (where.equals("new")) {
                moved++;
            }
        }
        assertTrue(moved > 200 && moved < 400, "about 30% moved, got " + moved);
    }

    @Test
    void rolloutsAreValidated() {
        Strangler s = new Strangler();
        assertThrows(IllegalArgumentException.class, () -> s.setRollout("/a", 101));
        assertThrows(IllegalArgumentException.class, () -> s.setRollout("/a", -1));
        assertThrows(IllegalArgumentException.class, () -> s.setRollout("a", 10));
    }

    @Test
    void aParallelRunAnswersWithLegacyAndRecordsDifferences() {
        ParallelRun<Integer> run = new ParallelRun<>();
        assertEquals(10, run.run("q1", () -> 10, () -> 10));
        assertEquals(20, run.run("q2", () -> 20, () -> 21));
        assertEquals(30, run.run("q3", () -> 30, () -> {
            throw new IllegalStateException("boom");
        }));
        assertEquals(3, run.samples());
        assertEquals(2, run.mismatches());
        assertEquals(List.of("q2: expected 20, got 21", "q3: candidate failed: boom"), run.recentMismatches());
    }

    @Test
    void onlyTheLastFewMismatchesAreKept() {
        ParallelRun<String> run = new ParallelRun<>();
        for (int i = 1; i <= 7; i++) {
            run.run("q" + i, () -> "a", () -> "b");
        }
        assertEquals(List.of("q3: expected a, got b", "q4: expected a, got b", "q5: expected a, got b",
                "q6: expected a, got b", "q7: expected a, got b"), run.recentMismatches());
    }

    @Test
    void switchingNeedsEnoughEvidence() {
        ParallelRun<Integer> run = new ParallelRun<>();
        for (int i = 0; i < 99; i++) {
            int n = i;
            run.run("q", () -> n, () -> n);
        }
        assertFalse(run.readyToSwitch(100, 0.01));
        run.run("q", () -> 1, () -> 2);
        assertTrue(run.readyToSwitch(100, 0.01));
        run.run("q", () -> 1, () -> 2);
        assertFalse(run.readyToSwitch(100, 0.01));
    }
}
