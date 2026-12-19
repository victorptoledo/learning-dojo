package dojo.library;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class Stage1MapperTest {

    static Database library() {
        Database db = new Database();
        db.insert("books", Map.of("isbn", "111", "title", "Dune", "available", "2"));
        db.insert("books", Map.of("isbn", "222", "title", "Emma", "available", "0"));
        db.insert("books", Map.of("isbn", "333", "title", "Ulysses", "available", "1"));
        db.insert("members", Map.of("id", "m1", "name", "Ana", "category", "STUDENT"));
        db.insert("members", Map.of("id", "m2", "name", "Bruno", "category", "SENIOR"));
        return db;
    }

    static String message(Runnable r) {
        return assertThrows(IllegalStateException.class, r::run).getMessage();
    }

    @Test
    void rowsBecomeObjectsAndBack() {
        Book dune = Mappers.book(Map.of("isbn", "111", "title", "Dune", "available", "2"));
        assertEquals("Dune", dune.title());
        assertEquals(2, dune.available());
        dune.lend();
        assertEquals(Map.of("isbn", "111", "title", "Dune", "available", "1"), Mappers.row(dune));
        Member ana = Mappers.member(Map.of("id", "m1", "name", "Ana", "category", "ADULT"), List::of);
        assertEquals(Member.Category.ADULT, ana.category());
        assertEquals("Ana", ana.name());
        assertEquals(new Loan("l1", "111", "m1", LocalDate.of(2026, 3, 1), false),
                Mappers.loan(Map.of("id", "l1", "isbn", "111", "member", "m1", "due", "2026-03-01", "returned", "false")));
    }

    @Test
    void badRowsSayWhatIsWrong() {
        assertEquals("bad row in books: available is 'two'",
                message(() -> Mappers.book(Map.of("isbn", "1", "title", "x", "available", "two"))));
        assertEquals("bad row in books: available is '-1'",
                message(() -> Mappers.book(Map.of("isbn", "1", "title", "x", "available", "-1"))));
        assertEquals("bad row in books: no title", message(() -> Mappers.book(Map.of("isbn", "1", "available", "1"))));
        assertEquals("bad row in members: category is 'student'",
                message(() -> Mappers.member(Map.of("id", "m", "name", "x", "category", "student"), List::of)));
        assertEquals("bad row in loans: due is '01/03/2026'", message(() -> Mappers.loan(
                Map.of("id", "l", "isbn", "1", "member", "m", "due", "01/03/2026", "returned", "false"))));
        assertEquals("bad row in loans: returned is 'yes'", message(() -> Mappers.loan(
                Map.of("id", "l", "isbn", "1", "member", "m", "due", "2026-03-01", "returned", "yes"))));
    }

    @Test
    void oneRowIsOneObjectInASession() {
        Database db = library();
        Session session = new Session(db);
        Book first = session.book("111").orElseThrow();
        Book again = session.book("111").orElseThrow();
        assertSame(first, again);
        assertEquals(1, db.queries);
        first.lend();
        assertEquals(1, session.book("111").orElseThrow().available());
        assertSame(session.member("m2").orElseThrow(), session.members(List.of("m2")).get(0));
        assertEquals(2, db.queries);
    }

    @Test
    void anotherSessionHasItsOwnObjects() {
        Database db = library();
        Book a = new Session(db).book("111").orElseThrow();
        Book b = new Session(db).book("111").orElseThrow();
        assertTrue(a != b);
    }

    @Test
    void manyAreLoadedInOneQueryAndOnlyTheOnesNotHeld() {
        Database db = library();
        Session session = new Session(db);
        Book dune = session.book("111").orElseThrow();
        List<Book> books = session.books(List.of("333", "111", "999", "222", "333"));
        assertEquals(List.of("Ulysses", "Dune", "Emma"), books.stream().map(Book::title).toList());
        assertSame(dune, books.get(1));
        assertEquals(List.of("SELECT books WHERE isbn IN (111)", "SELECT books WHERE isbn IN (333, 999, 222)"), db.log);
        session.books(List.of("111", "222"));
        assertEquals(2, db.queries);
    }

    @Test
    void nothingToLoadMeansNoQuery() {
        Database db = library();
        Session session = new Session(db);
        assertEquals(List.of(), session.books(List.of()));
        assertTrue(session.member("nobody").isEmpty());
        assertEquals(1, db.queries);
    }
}
