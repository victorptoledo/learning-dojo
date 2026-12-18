package dojo.smells;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeSet;

/** Where to refactor first: complex code that changes often, with the moves its smells call for. */
public final class RefactoringPlan {

    public record Hotspot(String type, int complexity, int churn, int score, List<String> smells, List<String> refactorings) {}

    public static final Map<String, String> REFACTORINGS = new LinkedHashMap<>();

    static {
        REFACTORINGS.put("god-class", "Extract Class");
        REFACTORINGS.put("large-class", "Extract Class");
        REFACTORINGS.put("long-method", "Extract Method");
        REFACTORINGS.put("duplicated-code", "Extract Method");
        REFACTORINGS.put("long-parameter-list", "Introduce Parameter Object");
        REFACTORINGS.put("feature-envy", "Move Method");
        REFACTORINGS.put("inappropriate-intimacy", "Move Field");
        REFACTORINGS.put("message-chain", "Hide Delegate");
    }

    private RefactoringPlan() {}

    static boolean concerns(Smell smell, String type) {
        String where = smell.where();
        return where.equals(type) || where.startsWith(type + ".") || List.of(where.split("<->")).contains(type);
    }

    public static List<Hotspot> plan(List<ClassInfo> classes, List<Commit> commits, List<Smell> smells, int top) {
        Map<String, Integer> churn = History.churn(commits);
        List<Hotspot> hotspots = new ArrayList<>();
        for (ClassInfo type : classes) {
            int complexity = type.methods().stream().mapToInt(MethodInfo::complexity).sum();
            int changes = churn.getOrDefault(type.name(), 0);
            int score = complexity * changes;
            if (score == 0) {
                continue;
            }
            TreeSet<String> kinds = new TreeSet<>();
            for (Smell smell : smells) {
                if (concerns(smell, type.name())) {
                    kinds.add(smell.kind());
                }
            }
            List<String> moves = new ArrayList<>();
            REFACTORINGS.forEach((kind, move) -> {
                if (kinds.contains(kind) && !moves.contains(move)) {
                    moves.add(move);
                }
            });
            hotspots.add(new Hotspot(type.name(), complexity, changes, score, List.copyOf(kinds), List.copyOf(moves)));
        }
        hotspots.sort(Comparator.comparingInt(Hotspot::score).reversed().thenComparing(Hotspot::type));
        return hotspots.subList(0, Math.min(top, hotspots.size()));
    }
}
