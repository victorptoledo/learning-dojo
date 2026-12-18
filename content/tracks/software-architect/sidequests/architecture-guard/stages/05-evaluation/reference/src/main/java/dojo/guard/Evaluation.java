package dojo.guard;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.TreeSet;

/** A lightweight architecture evaluation: a utility tree, risks and tradeoff points. See README.md. */
public final class Evaluation {

    public record Scenario(String id, String attribute, String text, char importance, char difficulty) {

        public Scenario {
            if ("HML".indexOf(importance) < 0 || "HML".indexOf(difficulty) < 0) {
                throw new IllegalArgumentException("rank with H, M or L");
            }
        }

        int rank() {
            return "LMH".indexOf(importance) * 3 + "LMH".indexOf(difficulty);
        }
    }

    /** A decision and its effect on scenarios: +1 supports it, -1 hurts it. */
    public record Decision(String id, String name, Map<String, Integer> effects) {

        public Decision {
            effects = Map.copyOf(effects);
            if (effects.values().stream().anyMatch(v -> v != 1 && v != -1)) {
                throw new IllegalArgumentException("an effect is +1 or -1");
            }
        }
    }

    private final Map<String, Scenario> scenarios = new LinkedHashMap<>();
    private final List<Decision> decisions = new ArrayList<>();

    public void scenario(Scenario scenario) {
        if (scenarios.putIfAbsent(scenario.id(), scenario) != null) {
            throw new IllegalArgumentException("duplicate scenario " + scenario.id());
        }
    }

    public void decision(Decision decision) {
        for (String id : decision.effects().keySet()) {
            if (!scenarios.containsKey(id)) {
                throw new IllegalArgumentException(decision.id() + " affects unknown scenario " + id);
            }
        }
        decisions.add(decision);
    }

    private List<Scenario> byPriority() {
        return scenarios.values().stream()
                .sorted(Comparator.comparingInt(Scenario::rank).reversed().thenComparing(Scenario::id))
                .toList();
    }

    public Map<String, List<String>> utilityTree() {
        Map<String, List<String>> tree = new TreeMap<>();
        for (Scenario s : byPriority()) {
            tree.computeIfAbsent(s.attribute(), k -> new ArrayList<>()).add("(" + s.importance() + "," + s.difficulty() + ") " + s.id());
        }
        return tree;
    }

    public List<String> risks() {
        List<String> risks = new ArrayList<>();
        for (Scenario s : byPriority()) {
            if (s.importance() != 'H') {
                continue;
            }
            List<String> hurting = new ArrayList<>();
            boolean supported = false;
            for (Decision d : decisions) {
                Integer effect = d.effects().get(s.id());
                if (effect != null && effect == 1) {
                    supported = true;
                } else if (effect != null) {
                    hurting.add(d.id());
                }
            }
            if (!supported) {
                risks.add(s.id() + " (" + s.attribute() + ") has no decision supporting it");
            }
            if (!hurting.isEmpty()) {
                risks.add(s.id() + " (" + s.attribute() + ") is hurt by " + String.join(", ", hurting));
            }
        }
        return risks;
    }

    public List<String> tradeoffs() {
        List<String> found = new ArrayList<>();
        for (Decision d : decisions) {
            TreeSet<String> up = new TreeSet<>();
            TreeSet<String> down = new TreeSet<>();
            d.effects().forEach((id, effect) -> (effect > 0 ? up : down).add(scenarios.get(id).attribute()));
            if (!up.isEmpty() && !down.isEmpty()) {
                found.add(d.id() + " " + d.name() + ": favours " + String.join(", ", up) + " over " + String.join(", ", down));
            }
        }
        return found;
    }

    public List<String> sensitivityPoints() {
        Map<String, List<String>> bySensitivity = new TreeMap<>();
        for (Scenario s : scenarios.values()) {
            List<String> who = decisions.stream().filter(d -> d.effects().containsKey(s.id())).map(Decision::id).toList();
            if (who.size() == 1) {
                bySensitivity.computeIfAbsent(who.get(0), k -> new ArrayList<>()).add(s.id());
            }
        }
        List<String> lines = new ArrayList<>();
        bySensitivity.forEach((d, ids) -> lines.add(d + " alone decides " + String.join(", ", ids)));
        return lines;
    }
}
