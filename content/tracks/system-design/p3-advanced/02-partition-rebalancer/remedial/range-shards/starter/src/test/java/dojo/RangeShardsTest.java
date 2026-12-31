package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class RangeShardsTest {
    @Test
    void the_first_split() {
        var shards = new RangeShards(3);
        for (String key : List.of("d", "a", "c")) {
            assertEquals(1, shards.put(key, key));
        }
        assertEquals(1, shards.put("b", "b"));
        assertEquals(List.of(new RangeShards.Shard(1, "", 2), new RangeShards.Shard(2, "c", 2)), shards.shards());
    }
}
