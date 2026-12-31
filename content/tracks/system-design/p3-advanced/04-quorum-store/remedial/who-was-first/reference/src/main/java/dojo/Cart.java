package dojo;

import dojo.Versions.Order;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.stream.Collectors;
import java.util.stream.Stream;

/** A shopping cart that can have several versions at once. */
public record Cart(List<Version> versions) {
    public record Version(Map<String, Integer> vector, Set<String> items) {}

    public static Cart empty() {
        return new Cart(List.of(new Version(Map.of(), Set.of())));
    }

    /** A write of somebody who has seen this cart. */
    public Cart put(String server, Set<String> items) {
        Map<String, Integer> seen = versions.stream().map(Version::vector).reduce(Map.of(), Versions::merge);
        return new Cart(List.of(new Version(Versions.next(seen, server), Set.copyOf(items))));
    }

    /** Puts two servers together again. */
    public Cart sync(Cart other) {
        List<Version> all = Stream.concat(versions.stream(), other.versions.stream()).distinct().toList();
        return new Cart(all.stream()
                .filter(one -> all.stream().noneMatch(two -> Versions.compare(one.vector(), two.vector()) == Order.BEFORE))
                .sorted(Comparator.comparing(version -> new TreeSet<>(version.items()).toString()))
                .toList());
    }

    public Set<String> items() {
        return versions.stream().flatMap(version -> version.items().stream()).collect(Collectors.toUnmodifiableSet());
    }
}
