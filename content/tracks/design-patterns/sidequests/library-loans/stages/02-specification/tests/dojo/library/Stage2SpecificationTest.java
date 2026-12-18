package dojo.library;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDate;
import java.util.List;
import org.junit.jupiter.api.Test;

class Stage2SpecificationTest {

    static final LocalDate TODAY = LocalDate.of(2026, 3, 10);
    static final Loan LATE = new Loan("L1", "dune", "ana", LocalDate.of(2026, 3, 1), false);
    static final Loan LATE_RETURNED = new Loan("L2", "dune", "bob", LocalDate.of(2026, 3, 1), true);
    static final Loan DUE_TODAY = new Loan("L3", "emma", "ana", TODAY, false);
    static final Loan LATER = new Loan("L4", "emma", "carla", LocalDate.of(2026, 4, 1), false);
    static final List<Loan> ALL = List.of(LATE, LATE_RETURNED, DUE_TODAY, LATER);

    @Test
    void overdueMeansNotReturnedAndPastTheDueDate() {
        LoanSpec overdue = LoanSpec.overdue(TODAY);
        assertTrue(overdue.test(LATE));
        assertFalse(overdue.test(LATE_RETURNED));
        assertFalse(overdue.test(DUE_TODAY));
        assertEquals(List.of(LATE), overdue.filter(ALL));
    }

    @Test
    void specsCombine() {
        assertEquals(List.of(DUE_TODAY), LoanSpec.byMember("ana").and(LoanSpec.overdue(TODAY).not()).filter(ALL));
        assertEquals(List.of(LATE, LATE_RETURNED, LATER), LoanSpec.forBook("dune").or(LoanSpec.byMember("carla")).filter(ALL));
    }

    @Test
    void theSameSpecBecomesSql() {
        assertEquals(new LoanSpec.Sql("returned = false AND due < ?", List.of(TODAY)), LoanSpec.overdue(TODAY).toSql());
        LoanSpec spec = LoanSpec.byMember("ana").and(LoanSpec.overdue(TODAY).or(LoanSpec.forBook("dune").not()));
        LoanSpec.Sql sql = spec.toSql();
        assertEquals("(member = ?) AND ((returned = false AND due < ?) OR (NOT (isbn = ?)))", sql.where());
        assertEquals(List.of("ana", TODAY, "dune"), sql.params());
    }

    @Test
    void valuesNeverGoIntoTheSqlText() {
        LoanSpec.Sql sql = LoanSpec.byMember("x' OR '1'='1").toSql();
        assertEquals("member = ?", sql.where());
        assertEquals(List.of("x' OR '1'='1"), sql.params());
    }

    @Test
    void specsAreValues() {
        assertEquals(LoanSpec.byMember("ana").and(LoanSpec.forBook("dune")), LoanSpec.byMember("ana").and(LoanSpec.forBook("dune")));
    }
}
