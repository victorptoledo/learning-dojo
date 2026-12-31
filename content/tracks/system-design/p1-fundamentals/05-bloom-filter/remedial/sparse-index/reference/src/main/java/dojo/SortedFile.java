package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.SortedMap;
import java.util.TreeMap;

/** A sorted file with a small index in memory. */
public class SortedFile {
    private final Disk disk;
    /** The first key of each block and the number of the block. */
    private final TreeMap<String, Integer> index = new TreeMap<>();

    private SortedFile(Disk disk) {
        this.disk = disk;
    }

    public static SortedFile write(Disk disk, SortedMap<String, String> data, int perBlock) {
        SortedFile file = new SortedFile(disk);
        List<Map.Entry<String, String>> block = new ArrayList<>();
        for (Map.Entry<String, String> entry : data.entrySet()) {
            block.add(entry);
            if (block.size() == perBlock) {
                file.append(block);
                block = new ArrayList<>();
            }
        }
        if (!block.isEmpty()) {
            file.append(block);
        }
        return file;
    }

    private void append(List<Map.Entry<String, String>> block) {
        index.put(block.getFirst().getKey(), disk.append(block));
    }

    public Optional<String> get(String key) {
        Map.Entry<String, Integer> block = index.floorEntry(key);
        if (block == null) {
            return Optional.empty();
        }
        return disk.read(block.getValue()).stream().filter(e -> e.getKey().equals(key)).map(Map.Entry::getValue).findFirst();
    }

    public List<Map.Entry<String, String>> range(String from, String to) {
        if (from.compareTo(to) >= 0) {
            return List.of();
        }
        String start = index.floorKey(from);
        SortedMap<String, Integer> blocks = start == null ? index.headMap(to) : index.subMap(start, to);
        return blocks.values().stream()
                .flatMap(block -> disk.read(block).stream())
                .filter(e -> e.getKey().compareTo(from) >= 0 && e.getKey().compareTo(to) < 0)
                .toList();
    }

    public int indexSize() {
        return index.size();
    }
}
