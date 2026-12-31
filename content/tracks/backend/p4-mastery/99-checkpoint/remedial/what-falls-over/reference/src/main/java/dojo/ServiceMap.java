package dojo;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.Deque;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.SortedSet;
import java.util.TreeSet;
import java.util.function.Function;

/** Knows which service needs which. */
public class ServiceMap {
    public record Effect(SortedSet<String> down, SortedSet<String> worse) {}

    private final List<Dependency> dependencies;
    private final SortedSet<String> services = new TreeSet<>();

    public ServiceMap(List<Dependency> dependencies) {
        this.dependencies = List.copyOf(dependencies);
        dependencies.forEach(d -> services.addAll(List.of(d.from(), d.to())));
    }

    /** Everything that can be reached over hard dependencies, in one direction. */
    private SortedSet<String> reach(String start, Function<Dependency, String> here, Function<Dependency, String> there) {
        if (!services.contains(start)) {
            throw new IllegalArgumentException("unknown service: " + start);
        }
        SortedSet<String> reached = new TreeSet<>(List.of(start));
        Deque<String> todo = new ArrayDeque<>(List.of(start));
        while (!todo.isEmpty()) {
            String service = todo.pop();
            for (Dependency d : dependencies) {
                if (d.hard() && here.apply(d).equals(service) && reached.add(there.apply(d))) {
                    todo.push(there.apply(d));
                }
            }
        }
        return reached;
    }

    public Effect fails(String service) {
        SortedSet<String> down = reach(service, Dependency::to, Dependency::from);
        SortedSet<String> worse = new TreeSet<>();
        for (Dependency d : dependencies) {
            if (down.contains(d.to()) && !down.contains(d.from())) {
                worse.add(d.from());
            }
        }
        return new Effect(down, worse);
    }

    public List<String> mostDangerous(int count) {
        return services.stream()
                .sorted(Comparator.comparingInt((String service) -> fails(service).down().size()).reversed().thenComparing(Comparator.naturalOrder()))
                .limit(count)
                .toList();
    }

    public double availability(String service, Map<String, Double> own) {
        return reach(service, Dependency::from, Dependency::to).stream().mapToDouble(own::get).reduce(1, (a, b) -> a * b);
    }

    public Optional<List<String>> startOrder() {
        List<String> order = new ArrayList<>();
        SortedSet<String> waiting = new TreeSet<>(services);
        while (!waiting.isEmpty()) {
            Optional<String> next = waiting.stream().filter(service -> dependencies.stream()
                    .noneMatch(d -> d.hard() && d.from().equals(service) && waiting.contains(d.to()))).findFirst();
            if (next.isEmpty()) {
                return Optional.empty();
            }
            order.add(next.get());
            waiting.remove(next.get());
        }
        return Optional.of(order);
    }
}
