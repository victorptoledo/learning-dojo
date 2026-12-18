package dojo.library;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.function.Consumer;

/** A fake database: rows by ISBN, a log of the statements it ran, and a switch to make the next transaction fail. */
public final class Database {

    public record Row(String isbn, String title, int available) {}

    /** What a transaction may do; nothing is applied until the whole transaction succeeds. */
    public interface Tx {
        void insert(Row row);

        void update(Row row);

        void delete(String isbn);
    }

    private final Map<String, Row> rows = new LinkedHashMap<>();
    public final List<String> statements = new ArrayList<>();
    public int loads;
    public int transactions;
    public boolean failNextTransaction;

    public void seed(Row row) {
        rows.put(row.isbn(), row);
    }

    public Optional<Row> load(String isbn) {
        loads++;
        return Optional.ofNullable(rows.get(isbn));
    }

    public Optional<Row> peek(String isbn) {
        return Optional.ofNullable(rows.get(isbn));
    }

    public void transaction(Consumer<Tx> work) {
        Map<String, Row> copy = new LinkedHashMap<>(rows);
        List<String> pending = new ArrayList<>();
        work.accept(new Tx() {
            @Override
            public void insert(Row row) {
                if (copy.putIfAbsent(row.isbn(), row) != null) {
                    throw new IllegalStateException("duplicate key " + row.isbn());
                }
                pending.add("INSERT " + row.isbn());
            }

            @Override
            public void update(Row row) {
                copy.put(row.isbn(), row);
                pending.add("UPDATE " + row.isbn() + " available=" + row.available());
            }

            @Override
            public void delete(String isbn) {
                copy.remove(isbn);
                pending.add("DELETE " + isbn);
            }
        });
        if (failNextTransaction) {
            failNextTransaction = false;
            throw new IllegalStateException("database unavailable");
        }
        rows.clear();
        rows.putAll(copy);
        statements.addAll(pending);
        transactions++;
    }
}
