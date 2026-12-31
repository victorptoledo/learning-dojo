package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/** Blocks with entries. Reading one is slow, so it counts. */
public class Disk {
    private final List<List<Map.Entry<String, String>>> blocks = new ArrayList<>();
    public int reads;

    /** Writes a block at the end and returns its number. */
    public int append(List<Map.Entry<String, String>> entries) {
        blocks.add(entries.stream().map(e -> Map.entry(e.getKey(), e.getValue())).toList());
        return blocks.size() - 1;
    }

    public List<Map.Entry<String, String>> read(int block) {
        reads++;
        return blocks.get(block);
    }

    public int size() {
        return blocks.size();
    }
}
