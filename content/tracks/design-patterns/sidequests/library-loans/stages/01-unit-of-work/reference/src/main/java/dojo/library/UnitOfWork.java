package dojo.library;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Tracks the books of one business operation and writes all their changes in one transaction. See README.md. */
public final class UnitOfWork {

    private final Database db;
    private final Map<String, Book> identityMap = new LinkedHashMap<>();
    private final Map<String, Database.Row> snapshots = new LinkedHashMap<>();
    private final List<Book> added = new ArrayList<>();
    private final List<Book> removed = new ArrayList<>();

    public UnitOfWork(Database db) {
        this.db = db;
    }

    public Book find(String isbn) {
        Book known = identityMap.get(isbn);
        if (known != null) {
            return removed.contains(known) ? null : known;
        }
        return db.load(isbn).map(row -> {
            Book book = new Book(row.isbn(), row.title(), row.available());
            identityMap.put(isbn, book);
            snapshots.put(isbn, row);
            return book;
        }).orElse(null);
    }

    public void add(Book book) {
        if (identityMap.containsKey(book.isbn())) {
            throw new IllegalStateException(book.isbn() + " is already tracked");
        }
        identityMap.put(book.isbn(), book);
        added.add(book);
    }

    public void remove(Book book) {
        if (identityMap.get(book.isbn()) != book) {
            throw new IllegalStateException(book.isbn() + " is not tracked by this unit of work");
        }
        if (added.remove(book)) {
            identityMap.remove(book.isbn());
            return;
        }
        removed.add(book);
    }

    public void commit() {
        db.transaction(tx -> {
            for (Book book : added) {
                tx.insert(row(book));
            }
            for (Map.Entry<String, Database.Row> entry : snapshots.entrySet()) {
                Book book = identityMap.get(entry.getKey());
                if (!removed.contains(book) && !row(book).equals(entry.getValue())) {
                    tx.update(row(book));
                }
            }
            for (Book book : removed) {
                tx.delete(book.isbn());
            }
        });
        clear();
    }

    public void rollback() {
        clear();
    }

    private void clear() {
        identityMap.clear();
        snapshots.clear();
        added.clear();
        removed.clear();
    }

    private static Database.Row row(Book book) {
        return new Database.Row(book.isbn(), book.title(), book.available());
    }
}
