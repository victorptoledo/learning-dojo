package dojo;

import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.stereotype.Component;

/** The flags that are on. */
@Component
public class Flags {
    private final Set<String> on = ConcurrentHashMap.newKeySet();

    public boolean isOn(String flag) {
        return on.contains(flag);
    }

    public void set(String... flags) {
        on.clear();
        on.addAll(Set.of(flags));
    }
}
