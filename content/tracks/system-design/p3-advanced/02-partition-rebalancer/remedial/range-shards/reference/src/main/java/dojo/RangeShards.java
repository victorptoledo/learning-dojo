package dojo;

import java.util.Collections;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.TreeMap;

/** Shards with ranges of keys that split when they are full. */
public class RangeShards {
    /** A shard: its number, where its range starts and how many keys it has. */
    public record Shard(int number, String from, int size) {}

    private record Data(int number, TreeMap<String, String> rows) {}

    private final int most;
    /** Each shard under the first key of its range. */
    private final TreeMap<String, Data> byStart = new TreeMap<>();

    public RangeShards(int most) {
        this.most = most;
        byStart.put("", new Data(1, new TreeMap<>()));
    }

    private Data shardOf(String key) {
        return byStart.floorEntry(key).getValue();
    }

    public int put(String key, String value) {
        Data shard = shardOf(key);
        shard.rows().put(key, value);
        if (shard.rows().size() > most) {
            split(shard);
        }
        return shardOf(key).number();
    }

    private void split(Data shard) {
        String middle = shard.rows().keySet().stream().skip(shard.rows().size() / 2).findFirst().orElseThrow();
        var upper = shard.rows().tailMap(middle, true);
        byStart.put(middle, new Data(byStart.size() + 1, new TreeMap<>(upper)));
        upper.clear();
    }

    public Optional<String> get(String key) {
        return Optional.ofNullable(shardOf(key).rows().get(key));
    }

    public Set<Integer> shardsFor(String from, String to) {
        Set<Integer> numbers = new LinkedHashSet<>();
        if (from.compareTo(to) < 0) {
            byStart.subMap(byStart.floorKey(from), to).values().forEach(shard -> numbers.add(shard.number()));
        }
        return numbers;
    }

    public List<Shard> shards() {
        return byStart.entrySet().stream()
                .map(e -> new Shard(e.getValue().number(), e.getKey(), e.getValue().rows().size()))
                .toList();
    }

    public static double hottest(List<Integer> writes) {
        return writes.stream().distinct().mapToDouble(shard -> Collections.frequency(writes, shard)).max().orElse(0) / Math.max(1, writes.size());
    }
}
