package dojo.guard;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** A C4 model as code: people, systems, containers and relationships, checked and drawn as views. See README.md. */
public final class C4Model {

    public enum Type { PERSON, SYSTEM, EXTERNAL_SYSTEM, CONTAINER }

    public record Element(String id, Type type, String name, String description, String technology, String parent) {}

    public record Relationship(String from, String to, String description, String technology) {}

    private final Map<String, Element> elements = new LinkedHashMap<>();
    private final List<Relationship> relationships = new ArrayList<>();

    private void add(Element element) {
        if (elements.putIfAbsent(element.id(), element) != null) {
            throw new IllegalArgumentException("duplicate id " + element.id());
        }
    }

    public void person(String id, String name, String description) {
        add(new Element(id, Type.PERSON, name, description, "", null));
    }

    public void system(String id, String name, String description, boolean external) {
        add(new Element(id, external ? Type.EXTERNAL_SYSTEM : Type.SYSTEM, name, description, "", null));
    }

    public void container(String id, String system, String name, String technology, String description) {
        Element parent = elements.get(system);
        if (parent == null || parent.type() == Type.PERSON || parent.type() == Type.CONTAINER) {
            throw new IllegalArgumentException(system + " is not a system");
        }
        add(new Element(id, Type.CONTAINER, name, description, technology, system));
    }

    public void relate(String from, String to, String description, String technology) {
        if (!elements.containsKey(from) || !elements.containsKey(to)) {
            throw new IllegalArgumentException("unknown element in " + from + " -> " + to);
        }
        relationships.add(new Relationship(from, to, description, technology));
    }

    public List<String> validate() {
        List<String> problems = new ArrayList<>();
        for (Element e : elements.values()) {
            if (e.description().isBlank()) {
                problems.add(e.id() + " has no description");
            }
            if (e.type() == Type.CONTAINER && e.technology().isBlank()) {
                problems.add(e.id() + " has no technology");
            }
        }
        for (Relationship r : relationships) {
            if (r.description().isBlank()) {
                problems.add(r.from() + " -> " + r.to() + " has no description");
            }
            if (elements.get(r.from()).type() == Type.CONTAINER && elements.get(r.to()).type() == Type.CONTAINER
                    && r.technology().isBlank()) {
                problems.add(r.from() + " -> " + r.to() + " has no technology");
            }
        }
        return problems;
    }

    private String systemOf(String id) {
        Element e = elements.get(id);
        return e.type() == Type.CONTAINER ? e.parent() : id;
    }

    private String declare(Element e) {
        return switch (e.type()) {
            case PERSON -> "Person(" + e.id() + ", \"" + e.name() + "\")";
            case SYSTEM -> "System(" + e.id() + ", \"" + e.name() + "\")";
            case EXTERNAL_SYSTEM -> "System_Ext(" + e.id() + ", \"" + e.name() + "\")";
            case CONTAINER -> "Container(" + e.id() + ", \"" + e.name() + "\", \"" + e.technology() + "\")";
        };
    }

    public List<String> contextView(String system) {
        Map<String, Set<String>> lifted = new LinkedHashMap<>();
        Set<String> shown = new LinkedHashSet<>();
        shown.add(system);
        for (Relationship r : relationships) {
            String from = systemOf(r.from());
            String to = systemOf(r.to());
            if (from.equals(to) || (!from.equals(system) && !to.equals(system))) {
                continue;
            }
            shown.add(from);
            shown.add(to);
            lifted.computeIfAbsent(from + "\n" + to, k -> new LinkedHashSet<>()).add(r.description());
        }
        List<String> lines = new ArrayList<>();
        for (Element e : elements.values()) {
            if (shown.contains(e.id())) {
                lines.add(declare(e));
            }
        }
        lifted.forEach((pair, descriptions) -> {
            String[] ft = pair.split("\n");
            lines.add("Rel(" + ft[0] + ", " + ft[1] + ", \"" + String.join("; ", descriptions) + "\")");
        });
        return lines;
    }

    public List<String> containerView(String system) {
        Set<String> shown = new LinkedHashSet<>();
        List<String> rels = new ArrayList<>();
        for (Relationship r : relationships) {
            boolean inFrom = systemOf(r.from()).equals(system) && !r.from().equals(system);
            boolean inTo = systemOf(r.to()).equals(system) && !r.to().equals(system);
            if (!inFrom && !inTo) {
                continue;
            }
            shown.add(r.from());
            shown.add(r.to());
            rels.add("Rel(" + r.from() + ", " + r.to() + ", \"" + r.description() + "\""
                    + (r.technology().isBlank() ? "" : ", \"" + r.technology() + "\"") + ")");
        }
        List<String> lines = new ArrayList<>();
        for (Element e : elements.values()) {
            if (e.type() == Type.CONTAINER && e.parent().equals(system)) {
                shown.add(e.id());
            }
        }
        lines.add("System_Boundary(" + system + ", \"" + elements.get(system).name() + "\")");
        for (Element e : elements.values()) {
            if (shown.contains(e.id())) {
                lines.add(declare(e));
            }
        }
        lines.addAll(rels);
        return lines;
    }
}
