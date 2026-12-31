package dojo;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;

/** Answers questions about what grows where. */
public final class Garden {
    private Garden() {}

    /** Each plant to its beds, both in order; unmodifiable. */
    public static Map<String, Set<Integer>> bedsByPlant(List<Planting> plantings) {
        Map<String, Set<Integer>> beds = new TreeMap<>();
        for (Planting planting : plantings) {
            beds.computeIfAbsent(planting.plant(), plant -> new TreeSet<>()).add(planting.bed());
        }
        beds.replaceAll((plant, numbers) -> Collections.unmodifiableSet(numbers));
        return Collections.unmodifiableMap(beds);
    }

    /** The beds with two or more different plants, in ascending order. */
    public static List<Integer> sharedBeds(List<Planting> plantings) {
        Map<Integer, Set<String>> plants = new TreeMap<>();
        for (Planting planting : plantings) {
            plants.computeIfAbsent(planting.bed(), bed -> new TreeSet<>()).add(planting.plant());
        }
        List<Integer> shared = new ArrayList<>();
        plants.forEach((bed, names) -> {
            if (names.size() >= 2) {
                shared.add(bed);
            }
        });
        return List.copyOf(shared);
    }

    /** The n plants in the most beds, most first, then by name. */
    public static List<String> mostSpread(List<Planting> plantings, int n) {
        Map<String, Set<Integer>> beds = bedsByPlant(plantings);
        List<String> names = new ArrayList<>(beds.keySet());
        names.sort(Comparator.<String>comparingInt(name -> beds.get(name).size()).reversed()
                .thenComparing(Comparator.naturalOrder()));
        return List.copyOf(names.subList(0, Math.min(n, names.size())));
    }
}
