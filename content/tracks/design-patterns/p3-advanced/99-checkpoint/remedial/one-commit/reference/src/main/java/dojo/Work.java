package dojo;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;

/** Collects changes of a table and writes them together. */
public class Work {
    private final Table table;
    /** What the table said about an id. */
    private final Map<Integer, Optional<Item>> loaded = new HashMap<>();
    /** What each changed id will be. Empty means deleted. */
    private final Map<Integer, Optional<Item>> changes = new TreeMap<>();

    public Work(Table table) {
        this.table = table;
    }

    public Optional<Item> get(int id) {
        Optional<Item> changed = changes.get(id);
        return changed != null ? changed : before(id);
    }

    private Optional<Item> before(int id) {
        return loaded.computeIfAbsent(id, table::read);
    }

    public void save(Item item) {
        changes.put(item.id(), Optional.of(item));
    }

    public void delete(int id) {
        changes.put(id, Optional.empty());
    }

    /** Writes all changes, or none. */
    public void commit() {
        Deque<Integer> done = new ArrayDeque<>();
        try {
            changes.forEach((id, item) -> {
                if (!item.equals(before(id))) {
                    put(id, item);
                    done.push(id);
                }
            });
        } catch (RuntimeException e) {
            done.forEach(id -> put(id, before(id)));
            throw e;
        }
        changes.clear();
        loaded.clear();
    }

    private void put(int id, Optional<Item> item) {
        item.ifPresentOrElse(table::write, () -> table.remove(id));
    }
}
