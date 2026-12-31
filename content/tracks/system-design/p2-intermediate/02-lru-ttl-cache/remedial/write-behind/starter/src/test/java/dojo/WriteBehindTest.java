package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class WriteBehindTest {
    @Test
    void many_steps_and_one_save() {
        List<Map<String, String>> saved = new ArrayList<>();
        var cache = new WriteBehind(new Store() {
            @Override
            public Optional<String> load(String key) {
                return Optional.empty();
            }

            @Override
            public void saveAll(Map<String, String> values) {
                saved.add(values);
            }
        }, 100);
        for (int step = 1; step <= 10; step++) {
            cache.put("ada", "step " + step);
        }
        assertEquals(Optional.of("step 10"), cache.get("ada"));
        assertEquals(1, cache.flush());
        assertEquals(List.of(Map.of("ada", "step 10")), saved);
    }
}
