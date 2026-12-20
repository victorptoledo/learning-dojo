package dojo.library;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.library.Container.Scope;
import java.time.Clock;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class Stage4FinesTest {

    static final FinePolicy ADULT = FinePolicy.perDay(50).afterGrace(2).cappedAt(1000);

    static Loan loan(String id, String due, boolean returned) {
        return new Loan(id, "111", "m1", LocalDate.parse(due), returned);
    }

    static Member member(Member.Category category, Loan... loans) {
        return new Member("m1", "Ana", category, () -> List.of(loans));
    }

    static Clock at(String day) {
        return Clock.fixed(Instant.parse(day + "T12:00:00Z"), ZoneId.of("UTC"));
    }

    @Test
    void policiesAreValuesThatCombine() {
        assertEquals(0, FinePolicy.none().cents(30));
        assertEquals(150, FinePolicy.perDay(50).cents(3));
        assertEquals(0, ADULT.cents(2));
        assertEquals(50, ADULT.cents(3));
        assertEquals(1000, ADULT.cents(40));
        FinePolicy withFee = FinePolicy.perDay(10).plus(days -> 200);
        assertEquals(230, withFee.cents(3));
        assertEquals(0, withFee.cents(0));
        assertThrows(IllegalArgumentException.class, () -> FinePolicy.perDay(-1));
        assertThrows(IllegalArgumentException.class, () -> FinePolicy.perDay(1).afterGrace(-1));
    }

    @Test
    void theOrderOfDecoratorsMatters() {
        assertEquals(300, FinePolicy.perDay(100).cappedAt(300).afterGrace(1).cents(10));
        assertEquals(300, FinePolicy.perDay(100).afterGrace(1).cappedAt(300).cents(10));
        assertEquals(100, FinePolicy.perDay(100).cappedAt(300).afterGrace(1).cents(2));
        assertEquals(1300, FinePolicy.perDay(100).plus(d -> 1000).cappedAt(1500).cents(3));
        assertEquals(1300, FinePolicy.perDay(100).cappedAt(1500).plus(d -> 1000).cents(3));
        assertEquals(2500, FinePolicy.perDay(100).cappedAt(1500).plus(d -> 1000).cents(20));
        assertEquals(1500, FinePolicy.perDay(100).plus(d -> 1000).cappedAt(1500).cents(20));
    }

    @Test
    void theCategoryChoosesThePolicy() {
        Fines fines = new Fines(Map.of(
                Member.Category.ADULT, ADULT,
                Member.Category.STUDENT, FinePolicy.perDay(20),
                Member.Category.SENIOR, FinePolicy.none()), at("2026-03-10"));
        Loan[] loans = {loan("l1", "2026-03-01", false), loan("l2", "2026-03-09", false), loan("l3", "2026-02-01", true),
                loan("l4", "2026-03-15", false)};
        assertEquals(350 + 0, fines.due(member(Member.Category.ADULT, loans)));
        assertEquals(180 + 20, fines.due(member(Member.Category.STUDENT, loans)));
        assertEquals(0, fines.due(member(Member.Category.SENIOR, loans)));
        assertEquals(List.of("l1: 9 days, 350 cents", "l2: 1 days, 0 cents"),
                fines.statement(member(Member.Category.ADULT, loans)));
    }

    @Test
    void aMissingPolicyIsAnError() {
        Fines fines = new Fines(Map.of(Member.Category.ADULT, ADULT), at("2026-03-10"));
        IllegalStateException e = assertThrows(IllegalStateException.class,
                () -> fines.due(member(Member.Category.SENIOR)));
        assertEquals("no fine policy for SENIOR", e.getMessage());
    }

    record FineSettings(long adultPerDay, int graceDays, long cap) {}

    @Test
    void theContainerWiresTheStrategies() {
        Container c = new Container();
        c.register(Clock.class, x -> at("2026-03-10"), Scope.SINGLETON);
        c.register(FineSettings.class, x -> new FineSettings(50, 2, 1000), Scope.SINGLETON);
        c.register(Fines.class, x -> {
            FineSettings s = x.get(FineSettings.class);
            return new Fines(Map.of(
                    Member.Category.ADULT, FinePolicy.perDay(s.adultPerDay()).afterGrace(s.graceDays()).cappedAt(s.cap()),
                    Member.Category.STUDENT, FinePolicy.none(),
                    Member.Category.SENIOR, FinePolicy.none()), x.get(Clock.class));
        }, Scope.SINGLETON);
        Fines fines = c.get(Fines.class);
        assertEquals(350, fines.due(member(Member.Category.ADULT, loan("l1", "2026-03-01", false))));
        assertEquals(3, c.created);
    }

    @Test
    void finesWorkOnMembersFromASession() {
        Database db = Stage2LazyLoadingTest.library();
        Session session = new Session(db);
        Fines fines = new Fines(Map.of(Member.Category.STUDENT, FinePolicy.perDay(20), Member.Category.SENIOR, FinePolicy.none()),
                at("2026-03-10"));
        assertEquals(180 + 20, fines.due(session.member("m1").orElseThrow()));
        assertEquals(0, fines.due(session.member("m2").orElseThrow()));
    }
}
