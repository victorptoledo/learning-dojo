package dojo.library;

/** Tracks the books of one business operation and writes all their changes in one transaction. See README.md. */
public final class UnitOfWork {

    public UnitOfWork(Database db) {
        throw new UnsupportedOperationException("todo: keep the database");
    }

    public Book find(String isbn) {
        throw new UnsupportedOperationException("todo: write find");
    }

    public void add(Book book) {
        throw new UnsupportedOperationException("todo: write add");
    }

    public void remove(Book book) {
        throw new UnsupportedOperationException("todo: write remove");
    }

    public void commit() {
        throw new UnsupportedOperationException("todo: write commit");
    }

    public void rollback() {
        throw new UnsupportedOperationException("todo: write rollback");
    }
}
