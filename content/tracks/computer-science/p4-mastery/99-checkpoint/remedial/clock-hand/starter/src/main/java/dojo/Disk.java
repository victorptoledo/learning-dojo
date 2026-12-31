package dojo;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** A disk that remembers what it did. A page that was never written is full of zeros. */
public class Disk {
    private final Map<Integer, int[]> pages = new HashMap<>();
    /** For example "read 3" and "write 3". */
    public final List<String> log = new ArrayList<>();

    public Page read(int id) {
        log.add("read " + id);
        return new Page(id, pages.getOrDefault(id, new int[4]).clone());
    }

    public void write(Page page) {
        log.add("write " + page.id);
        pages.put(page.id, page.data.clone());
    }
}
