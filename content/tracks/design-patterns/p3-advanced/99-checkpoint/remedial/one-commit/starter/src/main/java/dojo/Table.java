package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;

/** A small database table. It writes down what happens to it, and it can fail. */
public class Table {
    private final Map<Integer, Item> rows = new TreeMap<>();
    /** For example "read 1", "write 2", "remove 3". */
    public final List<String> log = new ArrayList<>();
    /** The next change of this id throws, once. */
    public Integer failOn;

    public Table(Item... items) {
        for (Item item : items) {
            rows.put(item.id(), item);
        }
    }

    public Optional<Item> read(int id) {
        log.add("read " + id);
        return Optional.ofNullable(rows.get(id));
    }

    public void write(Item item) {
        change("write", item.id());
        rows.put(item.id(), item);
    }

    public void remove(int id) {
        change("remove", id);
        rows.remove(id);
    }

    private void change(String what, int id) {
        if (failOn != null && failOn == id) {
            failOn = null;
            throw new IllegalStateException("the disk is full");
        }
        log.add(what + " " + id);
    }

    public List<Item> all() {
        return List.copyOf(rows.values());
    }
}
