package dojo;

import java.util.Map;
import java.util.Optional;

/** The slow database. */
public interface Store {
    Optional<String> load(String key);

    /** Saves everything or throws. The map keeps its order. */
    void saveAll(Map<String, String> values);
}
