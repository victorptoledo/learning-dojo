package dojo.smells;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.TreeSet;

/** What the version history says about the design: churn, shotgun surgery and classes that change together. */
public final class History {

    public record Coupling(String a, String b, int together, double confidence) {}

    private History() {}

    public static Map<String, Integer> churn(List<Commit> commits) {
        Map<String, Integer> churn = new TreeMap<>();
        for (Commit commit : commits) {
            for (String type : new TreeSet<>(commit.classes())) {
                churn.merge(type, 1, Integer::sum);
            }
        }
        return churn;
    }

    public static List<String> shotgun(List<Commit> commits, int maxClasses) {
        return commits.stream().filter(c -> new TreeSet<>(c.classes()).size() > maxClasses).map(Commit::id).toList();
    }

    public static List<Coupling> changeCoupling(List<Commit> commits, int minTogether, double minConfidence) {
        Map<String, Integer> churn = churn(commits);
        Map<String, Integer> pairs = new TreeMap<>();
        for (Commit commit : commits) {
            List<String> types = List.copyOf(new TreeSet<>(commit.classes()));
            for (int i = 0; i < types.size(); i++) {
                for (int j = i + 1; j < types.size(); j++) {
                    pairs.merge(types.get(i) + "\n" + types.get(j), 1, Integer::sum);
                }
            }
        }
        List<Coupling> found = new ArrayList<>();
        for (Map.Entry<String, Integer> e : pairs.entrySet()) {
            String[] ab = e.getKey().split("\n");
            int together = e.getValue();
            double confidence = (double) together / Math.min(churn.get(ab[0]), churn.get(ab[1]));
            confidence = Math.round(confidence * 100) / 100.0;
            if (together >= minTogether && confidence >= minConfidence) {
                found.add(new Coupling(ab[0], ab[1], together, confidence));
            }
        }
        found.sort(Comparator.comparingInt(Coupling::together).reversed()
                .thenComparing(Coupling::a).thenComparing(Coupling::b));
        return found;
    }
}
