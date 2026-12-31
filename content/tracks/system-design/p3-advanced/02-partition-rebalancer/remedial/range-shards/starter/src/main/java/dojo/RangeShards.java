package dojo;

import java.util.List;
import java.util.Optional;
import java.util.Set;

/** Shards with ranges of keys that split when they are full. */
public class RangeShards {
    /** A shard: its number, where its range starts and how many keys it has. */
    public record Shard(int number, String from, int size) {}

    public RangeShards(int most) {
        // todo
    }

    public int put(String key, String value) {
        throw new UnsupportedOperationException("todo put");
    }

    public Optional<String> get(String key) {
        throw new UnsupportedOperationException("todo get");
    }

    public Set<Integer> shardsFor(String from, String to) {
        throw new UnsupportedOperationException("todo shardsFor");
    }

    public List<Shard> shards() {
        throw new UnsupportedOperationException("todo shards");
    }

    public static double hottest(List<Integer> writes) {
        throw new UnsupportedOperationException("todo hottest");
    }
}
