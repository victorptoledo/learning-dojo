package dojo;

import java.util.Optional;

/** Collects changes of a table and writes them together. */
public class Work {
    public Work(Table table) {
        // todo
    }

    public Optional<Item> get(int id) {
        throw new UnsupportedOperationException("todo get");
    }

    public void save(Item item) {
        throw new UnsupportedOperationException("todo save");
    }

    public void delete(int id) {
        throw new UnsupportedOperationException("todo delete");
    }

    /** Writes all changes, or none. */
    public void commit() {
        throw new UnsupportedOperationException("todo commit");
    }
}
