package dojo;

import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.SortedSet;

/** Knows which service needs which. */
public class ServiceMap {
    public record Effect(SortedSet<String> down, SortedSet<String> worse) {}

    public ServiceMap(List<Dependency> dependencies) {
        // todo
    }

    public Effect fails(String service) {
        throw new UnsupportedOperationException("todo fails");
    }

    public List<String> mostDangerous(int count) {
        throw new UnsupportedOperationException("todo mostDangerous");
    }

    public double availability(String service, Map<String, Double> own) {
        throw new UnsupportedOperationException("todo availability");
    }

    public Optional<List<String>> startOrder() {
        throw new UnsupportedOperationException("todo startOrder");
    }
}
