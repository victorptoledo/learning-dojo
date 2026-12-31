package dojo;

import java.util.ArrayList;
import java.util.Collection;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.stream.Collectors;

/** What the commits say about the borders between modules. */
public class History {
    private final List<Set<String>> commits;

    public History(List<Set<String>> commits, int largest) {
        this.commits = commits.stream().filter(modules -> modules.size() <= largest).map(Set::copyOf).toList();
    }

    public int together(String a, String b) {
        return (int) commits.stream().filter(modules -> modules.contains(a) && modules.contains(b)).count();
    }

    public double coupling(String a, String b) {
        int fewer = Math.min(together(a, a), together(b, b));
        return fewer == 0 ? 0 : (double) together(a, b) / fewer;
    }

    private Set<String> modules() {
        return commits.stream().flatMap(Collection::stream).collect(Collectors.toCollection(TreeSet::new));
    }

    public List<Pair> pairs(int atLeast, double from) {
        List<Pair> pairs = new ArrayList<>();
        for (String a : modules()) {
            for (String b : modules()) {
                if (a.compareTo(b) < 0 && together(a, b) >= atLeast && coupling(a, b) >= from) {
                    pairs.add(new Pair(a, b, coupling(a, b)));
                }
            }
        }
        // The names are in order already, and sort keeps the order of equal pairs.
        pairs.sort(Comparator.comparingDouble(Pair::coupling).reversed());
        return pairs;
    }

    public List<Set<String>> services(int atLeast, double from) {
        Map<String, Set<String>> serviceOf = new HashMap<>();
        modules().forEach(module -> serviceOf.put(module, new TreeSet<>(Set.of(module))));
        for (Pair pair : pairs(atLeast, from)) {
            Set<String> joined = serviceOf.get(pair.first());
            joined.addAll(serviceOf.get(pair.second()));
            joined.forEach(module -> serviceOf.put(module, joined));
        }
        return new HashSet<>(serviceOf.values()).stream()
                .sorted(Comparator.comparingInt((Set<String> service) -> service.size()).reversed().thenComparing(service -> service.iterator().next()))
                .toList();
    }
}
