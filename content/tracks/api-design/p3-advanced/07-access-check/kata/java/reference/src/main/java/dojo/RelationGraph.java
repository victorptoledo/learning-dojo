package dojo;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/**
 * Zanzibar-style relation tuples "object#relation@subject", where a subject is a user
 * ("user:ana") or a userset ("group:eng#member"), and a fixed schema:
 * editor = direct editors + owners; viewer = direct viewers + editors + viewers of each parent.
 */
public final class RelationGraph {
    private final Map<String, Set<String>> subjects = new HashMap<>();

    public void write(String object, String relation, String subject) {
        subjects.computeIfAbsent(object + "#" + relation, k -> new HashSet<>()).add(subject);
    }

    public void delete(String object, String relation, String subject) {
        Set<String> set = subjects.get(object + "#" + relation);
        if (set != null) {
            set.remove(subject);
        }
    }

    public boolean check(String object, String relation, String user) {
        return check(object, relation, user, new HashSet<>());
    }

    private boolean check(String object, String relation, String user, Set<String> visited) {
        if (!visited.add(object + "#" + relation)) {
            return false;
        }
        for (String subject : subjects.getOrDefault(object + "#" + relation, Set.of())) {
            if (subject.equals(user)) {
                return true;
            }
            int hash = subject.indexOf('#');
            if (hash > 0 && check(subject.substring(0, hash), subject.substring(hash + 1), user, visited)) {
                return true;
            }
        }
        switch (relation) {
            case "editor" -> {
                return check(object, "owner", user, visited);
            }
            case "viewer" -> {
                if (check(object, "editor", user, visited)) {
                    return true;
                }
                for (String parent : subjects.getOrDefault(object + "#parent", Set.of())) {
                    if (check(parent, "viewer", user, visited)) {
                        return true;
                    }
                }
                return false;
            }
            default -> {
                return false;
            }
        }
    }
}
