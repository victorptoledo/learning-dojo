package dojo.guard;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;

/** A technology radar, edition after edition, and the check of what projects use against it. See README.md. */
public final class Radar {

    public enum Ring { ADOPT, TRIAL, ASSESS, HOLD }

    public record Blip(String name, String quadrant, Ring ring, String reason) {}

    public record Usage(String project, String technology) {}

    public static final int MAX_TRIALS = 3;

    private final List<String> editions = new ArrayList<>();
    private final List<Map<String, Blip>> blips = new ArrayList<>();

    public void publish(String edition, List<Blip> entries) {
        if (!editions.isEmpty() && edition.compareTo(editions.getLast()) <= 0) {
            throw new IllegalArgumentException("edition " + edition + " is not after " + editions.getLast());
        }
        Map<String, Blip> previous = blips.isEmpty() ? Map.of() : blips.getLast();
        Map<String, Blip> next = new LinkedHashMap<>();
        List<String> problems = new ArrayList<>();
        for (Blip blip : entries) {
            if (next.putIfAbsent(blip.name(), blip) != null) {
                problems.add(blip.name() + ": listed twice");
                continue;
            }
            if (blip.ring() == Ring.HOLD && (blip.reason() == null || blip.reason().isBlank())) {
                problems.add(blip.name() + ": HOLD needs a reason");
            }
            Blip before = previous.get(blip.name());
            if (before == null) {
                if (blip.ring() == Ring.ADOPT) {
                    problems.add(blip.name() + ": new entries start at TRIAL or below");
                }
            } else if (blip.ring().ordinal() < before.ring().ordinal() - 1) {
                problems.add(blip.name() + ": cannot go from " + before.ring() + " to " + blip.ring() + " in one edition");
            }
        }
        if (!problems.isEmpty()) {
            throw new IllegalArgumentException(String.join("; ", problems));
        }
        editions.add(edition);
        blips.add(next);
    }

    public Ring ring(String technology) {
        if (blips.isEmpty()) {
            return null;
        }
        Blip blip = blips.getLast().get(technology);
        return blip == null ? null : blip.ring();
    }

    public List<String> movements() {
        if (blips.isEmpty()) {
            return List.of();
        }
        Map<String, Blip> before = blips.size() > 1 ? blips.get(blips.size() - 2) : Map.of();
        Map<String, Blip> now = blips.getLast();
        Map<String, String> lines = new TreeMap<>();
        for (Blip blip : now.values()) {
            Blip old = before.get(blip.name());
            if (old == null) {
                lines.put(blip.name(), "new: " + blip.name() + " (" + blip.ring() + ")");
            } else if (old.ring() != blip.ring()) {
                lines.put(blip.name(), blip.name() + ": " + old.ring() + " -> " + blip.ring());
            }
        }
        for (String name : before.keySet()) {
            if (!now.containsKey(name)) {
                lines.put(name, "gone: " + name);
            }
        }
        return List.copyOf(lines.values());
    }

    public List<String> check(List<Usage> usages, Set<String> exceptions) {
        TreeSet<String> findings = new TreeSet<>();
        Map<String, TreeSet<String>> trials = new TreeMap<>();
        for (Usage usage : usages) {
            Ring ring = ring(usage.technology());
            String who = usage.project() + " uses " + usage.technology();
            if (exceptions.contains(usage.project() + ":" + usage.technology())) {
                continue;
            }
            if (ring == null) {
                findings.add(who + " (not on the radar)");
            } else if (ring == Ring.HOLD) {
                findings.add(who + " (HOLD: " + blips.getLast().get(usage.technology()).reason() + ")");
            } else if (ring == Ring.ASSESS) {
                findings.add(who + " (ASSESS: spikes only)");
            } else if (ring == Ring.TRIAL) {
                trials.computeIfAbsent(usage.technology(), t -> new TreeSet<>()).add(usage.project());
            }
        }
        trials.forEach((technology, projects) -> {
            if (projects.size() > MAX_TRIALS) {
                findings.add(technology + " is on TRIAL in " + projects.size() + " projects (at most " + MAX_TRIALS + ")");
            }
        });
        return List.copyOf(findings);
    }
}
