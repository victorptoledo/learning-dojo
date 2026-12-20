package dojo.library;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class Stage2LazyLoadingTest {

    static final LocalDate TODAY = LocalDate.of(2026, 3, 10);

    static void loan(Database db, String id, String isbn, String member, String due, boolean returned) {
        db.insert("loans", Map.of("id", id, "isbn", isbn, "member", member, "due", due, "returned", String.valueOf(returned)));
    }

    static Database library() {
        Database db = Stage1MapperTest.library();
        loan(db, "l1", "111", "m1", "2026-03-01", false);
        loan(db, "l2", "222", "m1", "2026-03-20", false);
        loan(db, "l3", "333", "m2", "2026-02-27", false);
        loan(db, "l4", "111", "m2", "2026-02-01", true);
        loan(db, "l5", "333", "m1", "2026-03-09", false);
        return db;
    }

    @Test
    void lazyLoadsOnceOnFirstUse() {
        int[] calls = {0};
        Lazy<String> lazy = new Lazy<>(() -> "loaded " + ++calls[0]);
        assertFalse(lazy.isLoaded());
        assertEquals(0, calls[0]);
        assertEquals("loaded 1", lazy.get());
        assertEquals("loaded 1", lazy.get());
        assertTrue(lazy.isLoaded());
        lazy.set("other");
        assertEquals("loaded 1", lazy.get());
        Lazy<String> filled = new Lazy<>(() -> {
            throw new AssertionError("must not load");
        });
        filled.set("from a batch");
        assertEquals("from a batch", filled.get());
    }

    @Test
    void aFailedLoadIsTriedAgain() {
        int[] calls = {0};
        Lazy<String> lazy = new Lazy<>(() -> {
            if (++calls[0] == 1) {
                throw new IllegalStateException("timeout");
            }
            return "ok";
        });
        assertThrows(IllegalStateException.class, lazy::get);
        assertFalse(lazy.isLoaded());
        assertEquals("ok", lazy.get());
    }

    @Test
    void loansLoadWhenFirstAskedFor() {
        Database db = library();
        Session session = new Session(db);
        Member ana = session.member("m1").orElseThrow();
        assertEquals(1, db.queries);
        assertEquals(List.of("l1", "l2", "l5"), ana.loans().stream().map(Loan::id).toList());
        assertEquals(2, db.queries);
        assertSame(ana.loans(), ana.loans());
        assertEquals(2, db.queries);
        assertEquals("SELECT loans WHERE member IN (m1)", db.log.get(1));
    }

    @Test
    void aMemberWithoutLoansHasAnEmptyList() {
        Database db = library();
        db.insert("members", Map.of("id", "m3", "name", "Caio", "category", "ADULT"));
        Session session = new Session(db);
        assertEquals(List.of(), session.member("m3").orElseThrow().loans());
    }

    @Test
    void preloadingFillsManyMembersInOneQuery() {
        Database db = library();
        Session session = new Session(db);
        Member ana = session.member("m1").orElseThrow();
        ana.loans();
        List<Member> members = session.members(List.of("m1", "m2"));
        int before = db.queries;
        session.preloadLoans(members);
        assertEquals(before + 1, db.queries);
        assertEquals("SELECT loans WHERE member IN (m2)", db.log.get(db.log.size() - 1));
        assertEquals(2, members.get(1).loans().size());
        session.preloadLoans(members);
        assertEquals(before + 1, db.queries);
    }

    @Test
    void theOverdueReport() {
        Database db = library();
        assertEquals(List.of(
                "Ana: Dune (due 2026-03-01, 9 days late)",
                "Ana: Ulysses (due 2026-03-09, 1 days late)",
                "Bruno: Ulysses (due 2026-02-27, 11 days late)"),
                Report.overdue(new Session(db), List.of("m2", "m1"), TODAY));
    }

    @Test
    void theReportTakesThreeQueriesForAnyNumberOfMembers() {
        Database db = library();
        List<String> ids = new ArrayList<>();
        for (int i = 10; i < 40; i++) {
            String id = "m" + i;
            ids.add(id);
            db.insert("members", Map.of("id", id, "name", "Member " + i, "category", "ADULT"));
            db.insert("books", Map.of("isbn", "9" + i, "title", "Book " + i, "available", "1"));
            loan(db, "x" + i, "9" + i, id, "2026-03-0" + (i % 9 + 1), false);
        }
        List<String> lines = Report.overdue(new Session(db), ids, TODAY);
        assertEquals(30, lines.size());
        assertEquals(3, db.queries);
        assertEquals("Member 10: Book 10 (due 2026-03-02, 8 days late)", lines.get(0));
    }

    @Test
    void aReportWithNothingLateQueriesNoBooks() {
        Database db = library();
        assertEquals(List.of(), Report.overdue(new Session(db), List.of("m1"), LocalDate.of(2026, 2, 1)));
        assertEquals(2, db.queries);
    }
}
