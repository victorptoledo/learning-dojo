package dojo.library;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class Stage1UnitOfWorkTest {

    static final String DUNE = "9780441013593";
    static final String EMMA = "9780141439587";

    private final Database db = new Database();

    @BeforeEach
    void seed() {
        db.seed(new Database.Row(DUNE, "Dune", 2));
        db.seed(new Database.Row(EMMA, "Emma", 1));
    }

    @Test
    void theIdentityMapReturnsOneObjectPerRow() {
        UnitOfWork uow = new UnitOfWork(db);
        Book first = uow.find(DUNE);
        assertSame(first, uow.find(DUNE));
        assertEquals(1, db.loads);
        assertNull(uow.find("0000000000000"));
    }

    @Test
    void onlyChangedBooksAreWritten() {
        UnitOfWork uow = new UnitOfWork(db);
        uow.find(DUNE).lend();
        uow.find(EMMA);
        uow.commit();
        assertEquals(List.of("UPDATE " + DUNE + " available=1"), db.statements);
        assertEquals(1, db.transactions);
    }

    @Test
    void aChangeUndoneIsNotAChange() {
        UnitOfWork uow = new UnitOfWork(db);
        Book dune = uow.find(DUNE);
        dune.lend();
        dune.giveBack();
        uow.commit();
        assertEquals(List.of(), db.statements);
    }

    @Test
    void insertsUpdatesThenDeletesInOneTransaction() {
        UnitOfWork uow = new UnitOfWork(db);
        uow.add(new Book("9780547928227", "The Hobbit", 3));
        uow.find(DUNE).lend();
        uow.remove(uow.find(EMMA));
        assertNull(uow.find(EMMA));
        uow.commit();
        assertEquals(List.of("INSERT 9780547928227", "UPDATE " + DUNE + " available=1", "DELETE " + EMMA), db.statements);
        assertEquals(1, db.transactions);
        assertEquals(Optional.empty(), db.peek(EMMA));
    }

    @Test
    void aBookAddedThenRemovedIsNeverWritten() {
        UnitOfWork uow = new UnitOfWork(db);
        Book hobbit = new Book("9780547928227", "The Hobbit", 3);
        uow.add(hobbit);
        uow.remove(hobbit);
        uow.commit();
        assertEquals(List.of(), db.statements);
    }

    @Test
    void misuseIsRefused() {
        UnitOfWork uow = new UnitOfWork(db);
        uow.find(DUNE);
        assertThrows(IllegalStateException.class, () -> uow.add(new Book(DUNE, "Dune", 1)));
        assertThrows(IllegalStateException.class, () -> uow.remove(new Book(EMMA, "Emma", 1)));
    }

    @Test
    void aFailedCommitWritesNothing() {
        UnitOfWork uow = new UnitOfWork(db);
        uow.find(DUNE).lend();
        uow.add(new Book("9780547928227", "The Hobbit", 3));
        db.failNextTransaction = true;
        assertThrows(IllegalStateException.class, uow::commit);
        assertEquals(List.of(), db.statements);
        assertEquals(2, db.peek(DUNE).orElseThrow().available());
        assertEquals(Optional.empty(), db.peek("9780547928227"));
    }

    @Test
    void rollbackForgetsEverything() {
        UnitOfWork uow = new UnitOfWork(db);
        uow.find(DUNE).lend();
        uow.rollback();
        Book fresh = uow.find(DUNE);
        assertEquals(2, fresh.available());
        assertEquals(2, db.loads);
        uow.commit();
        assertEquals(List.of(), db.statements);
    }

    @Test
    void afterACommitTheUnitStartsAfresh() {
        UnitOfWork uow = new UnitOfWork(db);
        uow.find(DUNE).lend();
        uow.commit();
        uow.find(DUNE).lend();
        uow.commit();
        assertEquals(List.of("UPDATE " + DUNE + " available=1", "UPDATE " + DUNE + " available=0"), db.statements);
    }
}
