package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.RangeShards.Shard;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.Random;
import java.util.TreeMap;
import org.junit.jupiter.api.Test;

class RangeShardsGradingTest {
    static RangeShards with(int most, String keys) {
        var shards = new RangeShards(most);
        for (String key : keys.split("")) {
            shards.put(key, key.toUpperCase());
        }
        return shards;
    }

    @Test
    void a_new_key_can_land_in_the_new_shard() {
        var shards = with(3, "abc");
        assertEquals(2, shards.put("d", "D"));
        assertEquals(1, shards.put("A", "1"));
        assertEquals(3, shards.put("bb", "1"));
        assertEquals(2, shards.put("c", "again"));
        assertEquals(Optional.of("again"), shards.get("c"));
        assertEquals(List.of(new Shard(1, "", 2), new Shard(3, "b", 2), new Shard(2, "c", 2)), shards.shards());
    }

    @Test
    void odd_numbers_and_many_splits() {
        // abc splits into a | bc, then bcd into b | cd, and so on.
        assertEquals(List.of(new Shard(1, "", 1), new Shard(2, "b", 1), new Shard(3, "c", 1), new Shard(4, "d", 2)), with(2, "abcde").shards());
    }

    @Test
    void a_shard_in_the_middle_can_split() {
        var shards = with(2, "amz");
        assertEquals(List.of(new Shard(1, "", 1), new Shard(2, "m", 2)), shards.shards());
        shards.put("b", "B");
        assertEquals(3, shards.put("c", "C"));
        assertEquals(List.of(new Shard(1, "", 1), new Shard(3, "b", 2), new Shard(2, "m", 2)), shards.shards());
    }

    @Test
    void the_same_key_again_never_splits() {
        var shards = with(2, "ab");
        for (int i = 0; i < 10; i++) {
            assertEquals(1, shards.put("a", "v" + i));
        }
        assertEquals(1, shards.shards().size());
        assertEquals(Optional.empty(), shards.get("x"));
    }

    @Test
    void which_shards_a_query_must_ask() {
        var shards = with(2, "abcde"); // starts: "", b, c, d
        assertEquals(List.of(1, 2, 3, 4), List.copyOf(shards.shardsFor("", "z")));
        assertEquals(List.of(2), List.copyOf(shards.shardsFor("b", "c")));
        assertEquals(List.of(2, 3), List.copyOf(shards.shardsFor("bb", "cc")));
        assertEquals(List.of(4), List.copyOf(shards.shardsFor("x", "z")));
        assertEquals(List.of(), List.copyOf(shards.shardsFor("c", "c")));
        assertEquals(List.of(), List.copyOf(shards.shardsFor("d", "a")));
    }

    @Test
    void the_trap_of_growing_keys() {
        assertEquals(0, RangeShards.hottest(List.of()));
        assertEquals(0.5, RangeShards.hottest(List.of(1, 2, 2, 3)));
        var byDate = new RangeShards(100);
        var mixed = new RangeShards(100);
        Random random = new Random(4);
        List<Integer> dateWrites = new ArrayList<>();
        List<Integer> mixedWrites = new ArrayList<>();
        for (int i = 0; i < 5_000; i++) {
            int date = byDate.put("%05d".formatted(i), "x");
            int any = mixed.put("%08d".formatted(random.nextInt(100_000_000)), "x");
            if (i >= 4_950) {
                dateWrites.add(date);
                mixedWrites.add(any);
            }
        }
        assertTrue(RangeShards.hottest(dateWrites) >= 0.5);
        assertTrue(RangeShards.hottest(mixedWrites) <= 0.2);
    }

    @Test
    void like_one_large_map() {
        Random random = new Random(9);
        var shards = new RangeShards(7);
        TreeMap<String, String> truth = new TreeMap<>();
        for (int i = 0; i < 3_000; i++) {
            String key = "k" + random.nextInt(900);
            int shard = shards.put(key, "v" + i);
            truth.put(key, "v" + i);
            assertTrue(shards.shardsFor(key, key + "\0").contains(shard));
        }
        truth.forEach((key, value) -> assertEquals(Optional.of(value), shards.get(key)));
        assertEquals(truth.size(), shards.shards().stream().mapToInt(Shard::size).sum());
        assertTrue(shards.shards().stream().allMatch(shard -> shard.size() <= 7));
    }
}
